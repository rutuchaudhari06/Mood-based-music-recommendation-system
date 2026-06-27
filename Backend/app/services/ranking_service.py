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
        - Demotes disliked songs (-100 score).
        - Sorts descending by final score.
        """
        if not songs:
            return []

        # Get all feedback for this user
        user_feedback = db.query(UserFeedback).filter(UserFeedback.user_id == user_id).all()
        feedback_map = {f.song_id: f.action for f in user_feedback}

        ranked_songs = []
        for song in songs:
            # Base score is the popularity score
            score = float(song.popularity_score)

            # Apply feedback adjustments
            action = feedback_map.get(song.id)
            if action == "like":
                score += 50.0
            elif action == "dislike":
                score -= 100.0

            ranked_songs.append({
                "id": song.id,
                "title": song.title,
                "artist": song.artist,
                "category": song.category,
                "score": round(score, 1),
                "moodTag": song.vibe,
                "albumCover": None,  # Placeholder for album cover
                "feedback": action
            })

        # Sort songs by score in descending order
        ranked_songs.sort(key=lambda x: x["score"], reverse=True)
        return ranked_songs


ranking_service = RankingService()
