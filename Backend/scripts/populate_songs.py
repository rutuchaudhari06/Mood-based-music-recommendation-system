import os
import sys
import time

# Ensure project root is in sys.path to resolve imports correctly
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from spotipy.exceptions import SpotifyException

from app.config import settings
from app.database.db import SessionLocal, migrate_database
from app.database.models import Song
from app.services.recommendation_service import CATEGORY_VIBE_QUERIES

# Initialize Spotify Client Credentials
if not settings.spotify_client_id or not settings.spotify_client_secret:
    print("ERROR: SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET must be set in the .env file.")
    sys.exit(1)

auth_manager = SpotifyClientCredentials(
    client_id=settings.spotify_client_id,
    client_secret=settings.spotify_client_secret
)
sp = spotipy.Spotify(auth_manager=auth_manager)


def search_with_retry(query: str, limit: int = 10, offset: int = 0, retries: int = 3, backoff: float = 2.0) -> list:
    """
    Executes Spotify track search with retries, exponential backoff, and rate limit handling.
    """
    for attempt in range(retries):
        try:
            results = sp.search(q=query, type='track', limit=limit, offset=offset)
            return results.get('tracks', {}).get('items', [])
        except SpotifyException as e:
            if e.http_status == 429:
                retry_after = int(e.headers.get("Retry-After", 5))
                print(f"Rate limited (429) by Spotify. Waiting {retry_after} seconds...")
                time.sleep(retry_after)
            else:
                print(f"Spotify API Error: {e}. Attempt {attempt + 1} of {retries}...")
                time.sleep(backoff ** attempt)
        except Exception as e:
            print(f"Unexpected API error: {e}. Attempt {attempt + 1} of {retries}...")
            time.sleep(backoff ** attempt)
    return []


def fetch_tracks_paginated(query: str, target_count: int = 50) -> list:
    """
    Fetches up to target_count tracks for a query by paginating with a limit of 10.
    """
    all_tracks = []
    limit = 10
    pages = (target_count + limit - 1) // limit  # Ceiling division
    for page in range(pages):
        offset = page * limit
        tracks = search_with_retry(query, limit=limit, offset=offset)
        if not tracks:
            break
        all_tracks.extend(tracks)
        # Sleep slightly between page fetches to be gentle to the API
        time.sleep(0.1)
    return all_tracks[:target_count]


def main():
    print("Initializing Database Migration check...")
    migrate_database()

    # Query existing track IDs from db to avoid inserting duplicates
    db = SessionLocal()
    try:
        existing_tracks = db.query(Song.spotify_track_id).all()
        seen_track_ids = {t[0] for t in existing_tracks}
        print(f"Loaded {len(seen_track_ids)} existing track IDs from database.")
    except Exception as e:
        print(f"Error querying existing tracks: {e}")
        seen_track_ids = set()
    finally:
        db.close()

    total_added = 0
    total_duplicates = 0
    start_time = time.time()

    # Iterate over all Category × Vibe query combinations
    for category, vibe_queries in CATEGORY_VIBE_QUERIES.items():
        for vibe, query in vibe_queries.items():
            if not query:
                continue

            print(f"Searching Category: '{category}' | Vibe: '{vibe}' -> Query: '{query}'...")
            tracks = fetch_tracks_paginated(query, target_count=50)

            if not tracks:
                print("  No tracks returned from Spotify.")
                continue

            db_session = SessionLocal()
            try:
                batch_songs = []
                for track in tracks:
                    track_id = track.get("id")
                    if not track_id:
                        continue

                    # In-memory and DB check for duplicates
                    if track_id in seen_track_ids:
                        total_duplicates += 1
                        continue

                    # Format artists string
                    artists = ", ".join([art["name"] for art in track.get("artists", [])])
                    # Fetch album images
                    images = track.get("album", {}).get("images", [])
                    album_art = images[0]["url"] if images else None
                    # Get External URL
                    spotify_url = track.get("external_urls", {}).get("spotify")

                    song = Song(
                        spotify_track_id=track_id,
                        title=track.get("name"),
                        artist=artists,
                        album=track.get("album", {}).get("name"),
                        category=category,
                        vibe=vibe,
                        spotify_url=spotify_url,
                        album_art=album_art,
                        preview_url=track.get("preview_url"),
                        popularity_score=float(track.get("popularity", 0)),
                        duration_ms=track.get("duration_ms", 0)
                    )
                    batch_songs.append(song)
                    seen_track_ids.add(track_id)

                if batch_songs:
                    db_session.bulk_save_objects(batch_songs)
                    db_session.commit()
                    total_added += len(batch_songs)
                    print(f"  Successfully added {len(batch_songs)} new unique songs. Database Total: {len(seen_track_ids)}")
                else:
                    print("  No new unique songs found in this batch.")
            except Exception as e:
                db_session.rollback()
                print(f"  Database Error saving batch: {e}")
            finally:
                db_session.close()

            # Respect rate limits with a small sleep delay
            time.sleep(0.3)

    duration = time.time() - start_time
    print("\n" + "=" * 50)
    print("POPULATION PROCESS COMPLETED SUCCESSFULLY")
    print(f"Time Taken: {duration:.2f} seconds")
    print(f"Total Unique Songs Added: {total_added}")
    print(f"Total Duplicate Songs Ignored: {total_duplicates}")
    print(f"Total Songs in Database: {len(seen_track_ids)}")
    print("=" * 50)


if __name__ == "__main__":
    main()
