from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.database.models import User, Song, UserFeedback
from app.schemas.request_response import FeedbackRequest, FeedbackResponse

router = APIRouter(tags=["User Feedback"])


@router.post("/feedback", response_model=FeedbackResponse)
def record_feedback(payload: FeedbackRequest, db: Session = Depends(get_db)):
    """
    Accepts user feedback action (like/dislike) for a song and stores it in the database.
    Ensures that the user and song exist (and automatically creates the user if they don't exist yet).
    """
    # 1. Validate song exists
    song = db.query(Song).filter(Song.id == payload.song_id).first()
    if not song:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Song with ID {payload.song_id} not found."
        )

    # 2. Check if user exists, create if not
    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        user = User(id=payload.user_id, username=f"user_{payload.user_id}")
        db.add(user)
        db.commit()
        db.refresh(user)

    # 3. Check for existing feedback
    existing_feedback = db.query(UserFeedback).filter(
        UserFeedback.user_id == payload.user_id,
        UserFeedback.song_id == payload.song_id
    ).first()

    try:
        if existing_feedback:
            # Update existing action
            existing_feedback.action = payload.action
        else:
            # Create new feedback
            new_feedback = UserFeedback(
                user_id=payload.user_id,
                song_id=payload.song_id,
                action=payload.action
            )
            db.add(new_feedback)

        db.commit()
        return FeedbackResponse(
            success=True,
            message=f"Feedback recorded successfully"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to record feedback: {str(e)}"
        )
