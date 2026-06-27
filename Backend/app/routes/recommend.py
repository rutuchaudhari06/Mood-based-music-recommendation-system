from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas.request_response import RecommendationRequest, RecommendationResponse
from app.services.emotion_service import emotion_service
from app.services.recommendation_service import recommendation_service
from app.services.ranking_service import ranking_service

router = APIRouter(tags=["Music Recommendation"])


@router.post("/recommend", response_model=RecommendationResponse)
def get_song_recommendations(payload: RecommendationRequest, db: Session = Depends(get_db)):
    """
    Accepts user text input and selected categories, predicts the emotional vibe,
    fetches matching recommendations using search queries, ranks them,
    and returns the ranked recommendation results.
    """
    try:
        vibe, ranked_songs = recommendation_service.get_recommendations(
            db=db,
            moodText=payload.moodText,
            categories=payload.selectedCategories,
            user_id=1
        )
        return RecommendationResponse(vibe=vibe, songs=ranked_songs)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate recommendations: {str(e)}"
        )
