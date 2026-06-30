from pydantic import BaseModel, Field
from typing import List, Optional


class PredictionRequest(BaseModel):
    text: str = Field(..., description="User's input text expressing their feelings/mood")


class PredictionResponse(BaseModel):
    vibe: str = Field(..., description="Predicted emotional vibe")
    confidence: float = Field(..., description="Prediction confidence score")


class RecommendationRequest(BaseModel):
    moodText: str = Field(..., description="User's input text expressing their mood")
    selectedCategories: Optional[List[str]] = Field(default=[], description="Selected categories filter")


class SongRecommendation(BaseModel):
    id: int
    title: str
    artist: str
    category: str
    score: float
    moodTag: Optional[str] = None
    albumCover: Optional[str] = None
    feedback: Optional[str] = None
    spotify_url: Optional[str] = None
    preview_url: Optional[str] = None
    spotify_track_id: Optional[str] = None
    duration_ms: Optional[int] = None
    album: Optional[str] = None

    class Config:
        from_attributes = True


class RecommendationResponse(BaseModel):
    vibe: str
    songs: List[SongRecommendation]


class FeedbackRequest(BaseModel):
    user_id: int
    song_id: int
    action: str = Field(..., description="Action: 'like' or 'dislike'")


class FeedbackResponse(BaseModel):
    success: bool
    message: str
