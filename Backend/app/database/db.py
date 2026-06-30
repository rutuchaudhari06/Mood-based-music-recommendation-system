"""
Database configuration and session lifecycle management.
Supports PostgreSQL with fallback to SQLite for development.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

DATABASE_URL = settings.database_url

if DATABASE_URL.startswith("sqlite"):
    # SQLite requires check_same_thread=False for multithreaded environments like FastAPI
    engine = create_engine(
        DATABASE_URL, connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Dependency injection generator to yield db session.
    Closes the session automatically when the request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def migrate_database():
    """
    Safely migrates SQLite schema if columns are missing in songs table,
    and creates the new feedback table.
    """
    import sqlite3
    import os
    
    url = DATABASE_URL
    if not url.startswith("sqlite"):
        # We only need SQLite local migration handling
        return

    db_file = url.replace("sqlite:///", "")
    if not os.path.exists(db_file):
        return

    print(f"Checking database at {db_file} for migrations...")
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    try:
        # Check songs table columns
        cursor.execute("PRAGMA table_info(songs)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if columns and "spotify_track_id" not in columns:
            print("Migrating songs table to new schema...")
            # 1. Rename old songs table
            cursor.execute("ALTER TABLE songs RENAME TO songs_old")
            
            # 2. Create new songs table
            cursor.execute("""
                CREATE TABLE songs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    spotify_track_id TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    artist TEXT NOT NULL,
                    album TEXT,
                    category TEXT NOT NULL,
                    vibe TEXT NOT NULL,
                    spotify_url TEXT,
                    album_art TEXT,
                    preview_url TEXT,
                    popularity_score REAL DEFAULT 0.0,
                    duration_ms INTEGER
                )
            """)
            
            # Indexes
            cursor.execute("CREATE INDEX ix_songs_id ON songs (id)")
            cursor.execute("CREATE INDEX ix_songs_spotify_track_id ON songs (spotify_track_id)")
            cursor.execute("CREATE INDEX ix_songs_title ON songs (title)")
            cursor.execute("CREATE INDEX ix_songs_artist ON songs (artist)")
            cursor.execute("CREATE INDEX ix_songs_category ON songs (category)")
            cursor.execute("CREATE INDEX ix_songs_vibe ON songs (vibe)")
            
            # Copy old songs
            cursor.execute("SELECT id, title, artist, category, vibe, popularity_score FROM songs_old")
            old_songs = cursor.fetchall()
            for song in old_songs:
                old_id, title, artist, category, vibe, pop_score = song
                temp_track_id = f"legacy_{old_id}"
                cursor.execute("""
                    INSERT OR IGNORE INTO songs (id, spotify_track_id, title, artist, category, vibe, popularity_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (old_id, temp_track_id, title, artist, category, vibe, pop_score))
            
            # Drop old table
            cursor.execute("DROP TABLE songs_old")
            print("Songs table migrated successfully.")
        
        # Check feedback table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='feedback'")
        if not cursor.fetchone():
            print("Creating feedback table...")
            cursor.execute("""
                CREATE TABLE feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    song_id INTEGER NOT NULL,
                    feedback TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(song_id) REFERENCES songs(id) ON DELETE CASCADE
                )
            """)
            cursor.execute("CREATE INDEX ix_feedback_id ON feedback (id)")
            print("Feedback table created successfully.")
            
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"Error during safe database migration: {e}")
    finally:
        conn.close()

