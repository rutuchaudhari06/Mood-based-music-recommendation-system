from fastapi import APIRouter, HTTPException, status
from app.schemas.request_response import PredictionRequest, PredictionResponse
from app.services.emotion_service import emotion_service

router = APIRouter(tags=["Emotion Prediction"])


@router.post("/predict", response_model=PredictionResponse)
def predict_emotion(payload: PredictionRequest):
    """
    Accepts text input from the React frontend, preprocesses it, and
    predicts the emotional vibe and confidence score using the ML model.
    """
    try:
        vibe, confidence = emotion_service.predict_vibe(payload.text)
        return PredictionResponse(vibe=vibe, confidence=confidence)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to predict emotion: {str(e)}"
        )
