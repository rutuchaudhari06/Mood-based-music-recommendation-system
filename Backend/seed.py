import os
import sys

# Add app to path if executing directly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database.db import SessionLocal, engine, Base
from app.database.models import Song, User

songs_data = [
    # Vibe: romantic_yearning
    {"title": "Perfect", "artist": "Ed Sheeran", "category": "Pop", "vibe": "romantic_yearning", "popularity_score": 95.0},
    {"title": "Tum Se Hi", "artist": "Mohit Chauhan", "category": "Bollywood", "vibe": "romantic_yearning", "popularity_score": 90.0},
    {"title": "Valamiya", "artist": "Jigar Saraiya", "category": "Indie", "vibe": "romantic_yearning", "popularity_score": 85.0},
    {"title": "Ishq", "artist": "Amir Ameer", "category": "Indie", "vibe": "romantic_yearning", "popularity_score": 88.0},
    {"title": "Adiye", "artist": "Sid Sriram", "category": "Pop", "vibe": "romantic_yearning", "popularity_score": 89.0},
    {"title": "Yellow", "artist": "Coldplay", "category": "Rock", "vibe": "romantic_yearning", "popularity_score": 93.0},

    # Vibe: late_night_feels
    {"title": "Midnight City", "artist": "M83", "category": "Chill", "vibe": "late_night_feels", "popularity_score": 87.0},
    {"title": "Nightcall", "artist": "Kavinsky", "category": "Chill", "vibe": "late_night_feels", "popularity_score": 85.0},
    {"title": "Tu Jaane Na", "artist": "Atif Aslam", "category": "Bollywood", "vibe": "late_night_feels", "popularity_score": 91.0},
    {"title": "Pasoori", "artist": "Ali Sethi", "category": "Indie", "vibe": "late_night_feels", "popularity_score": 94.0},
    {"title": "Night Owls", "artist": "Lofi Sleep", "category": "Lo-fi", "vibe": "late_night_feels", "popularity_score": 80.0},
    {"title": "Ghalat Fehmi", "artist": "Asim Azhar", "category": "Pop", "vibe": "late_night_feels", "popularity_score": 86.0},

    # Vibe: main_character_energy
    {"title": "Lose Yourself", "artist": "Eminem", "category": "Hip-Hop", "vibe": "main_character_energy", "popularity_score": 97.0},
    {"title": "Starboy", "artist": "The Weeknd", "category": "Pop", "vibe": "main_character_energy", "popularity_score": 96.0},
    {"title": "Apna Time Aayega", "artist": "Ranveer Singh", "category": "Hip-Hop", "vibe": "main_character_energy", "popularity_score": 92.0},
    {"title": "Brown Munde", "artist": "AP Dhillon", "category": "Hip-Hop", "vibe": "main_character_energy", "popularity_score": 93.0},
    {"title": "Eye of the Tiger", "artist": "Survivor", "category": "Rock", "vibe": "main_character_energy", "popularity_score": 94.0},
    {"title": "Aaluma Doluma", "artist": "Anirudh Ravichander", "category": "Pop", "vibe": "main_character_energy", "popularity_score": 89.0},

    # Vibe: heartbreak_healing
    {"title": "Someone Like You", "artist": "Adele", "category": "Pop", "vibe": "heartbreak_healing", "popularity_score": 96.0},
    {"title": "Fix You", "artist": "Coldplay", "category": "Rock", "vibe": "heartbreak_healing", "popularity_score": 94.0},
    {"title": "Channa Mereya", "artist": "Arijit Singh", "category": "Bollywood", "vibe": "heartbreak_healing", "popularity_score": 95.0},
    {"title": "Mann Mera", "artist": "Gajendra Verma", "category": "Pop", "vibe": "heartbreak_healing", "popularity_score": 88.0},
    {"title": "Radha Ne Shyam", "artist": "Sachin-Jigar", "category": "Indie", "vibe": "heartbreak_healing", "popularity_score": 82.0},
    {"title": "Po Nee Po", "artist": "Anirudh Ravichander", "category": "Pop", "vibe": "heartbreak_healing", "popularity_score": 90.0},

    # Vibe: escapism_daydreaming
    {"title": "Lucid Dreams", "artist": "Juice WRLD", "category": "Hip-Hop", "vibe": "escapism_daydreaming", "popularity_score": 93.0},
    {"title": "Intro", "artist": "The xx", "category": "Indie", "vibe": "escapism_daydreaming", "popularity_score": 89.0},
    {"title": "Kun Faya Kun", "artist": "A.R. Rahman", "category": "Bollywood", "vibe": "escapism_daydreaming", "popularity_score": 95.0},
    {"title": "Clair de Lune", "artist": "Claude Debussy", "category": "Classical", "vibe": "escapism_daydreaming", "popularity_score": 88.0},
    {"title": "Gymnopedie No.1", "artist": "Erik Satie", "category": "Classical", "vibe": "escapism_daydreaming", "popularity_score": 85.0},
    {"title": "Lofi Rain", "artist": "Chill Beats", "category": "Lo-fi", "vibe": "escapism_daydreaming", "popularity_score": 82.0},

    # Vibe: chaotic_energy
    {"title": "Till I Collapse", "artist": "Eminem", "category": "Hip-Hop", "vibe": "chaotic_energy", "popularity_score": 95.0},
    {"title": "Welcome to the Jungle", "artist": "Guns N' Roses", "category": "Rock", "vibe": "chaotic_energy", "popularity_score": 92.0},
    {"title": "Animals", "artist": "Martin Garrix", "category": "Trending", "vibe": "chaotic_energy", "popularity_score": 90.0},
    {"title": "Kar Kar Gillo", "artist": "Gujarati Folk", "category": "Folk & Acoustic", "vibe": "chaotic_energy", "popularity_score": 80.0},
    {"title": "Naatu Naatu", "artist": "Rahul Sipligunj", "category": "Bollywood", "vibe": "chaotic_energy", "popularity_score": 94.0},
    {"title": "Bones", "artist": "Imagine Dragons", "category": "Rock", "vibe": "chaotic_energy", "popularity_score": 93.0}
]


def seed_db():
    print("Dropping existing database tables...")
    Base.metadata.drop_all(bind=engine)
    print("Initializing database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Clear existing songs
        print("Clearing existing songs...")
        db.query(Song).delete()

        # Seed songs
        print(f"Seeding {len(songs_data)} songs...")
        for item in songs_data:
            song = Song(**item)
            db.add(song)

        # Create default user with ID = 1 if it doesn't exist
        user_exists = db.query(User).filter(User.id == 1).first()
        if not user_exists:
            print("Creating default user with ID=1...")
            db.add(User(id=1, username="default_user"))

        db.commit()
        print("Database seeded successfully!")
    except Exception as e:
        db.rollback()
        print("Error seeding database:", e)
    finally:
        db.close()


if __name__ == "__main__":
    seed_db()
