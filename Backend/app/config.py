from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Mood-Based Music Recommendation API"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./mood_music.db"

    # ML Paths
    model_path: str = "ml/emotion_model.pkl"
    vectorizer_path: str = "ml/tfidf_vectorizer.pkl"

    # Spotify API credentials
    spotify_client_id: str = ""
    spotify_client_secret: str = ""


settings = Settings()

