from sqlalchemy.orm import Session
from app.database.models import Song, UserFeedback
from typing import List


class RankingService:
    def rank_songs(
        self,
        db: Session,
        songs: List[Song],
        user_id: int
    ) -> List[dict]:
        """
        Ranks candidate songs based on popularity_score and user feedback history.
        - Boosts liked songs (+50 score).
        - Removes disliked songs entirely from results.
        - Sorts descending by final score.
        """
        if not songs:
            return []

        # Get all feedback for this user in one query
        user_feedback = (
            db.query(UserFeedback)
            .filter(UserFeedback.user_id == user_id)
            .all()
        )
        feedback_map = {f.song_id: f.action for f in user_feedback}

        ranked_songs = []
        for song in songs:
            action = feedback_map.get(song.id)

            # Hard remove disliked songs — don't show them at all
            if action == "dislike":
                continue

            # Base score from Spotify popularity (0-100 scale)
            score = float(song.popularity_score)

            # Boost liked songs so they appear at the top
            if action == "like":
                score += 50.0

            ranked_songs.append({
                "id": song.id,
                "title": song.title,          # key is "title" not "name"
                "artist": song.artist,
                "category": song.category,
                "score": round(score, 1),
                "moodTag": song.vibe,
                "albumCover": song.album_art,
                "feedback": action,            # None, "like"
                "spotify_url": song.spotify_url,
                "preview_url": song.preview_url,
                "spotify_track_id": song.spotify_track_id,
                "duration_ms": song.duration_ms,
                "album": song.album
            })

        # Sort by score descending
        ranked_songs.sort(key=lambda x: x["score"], reverse=True)
        return ranked_songs


ranking_service = RankingService()