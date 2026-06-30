# Backend Modules, Database & Configurations

This document provides a detailed breakdown of each code file within the **Backend** FastAPI microservice (`Backend/`).

---

## 1. Core Server & Routing Modules

### 1.1 `app/main.py`
*   **Purpose**: Web server entry point. Configures the ASGI framework, registers routers, handles CORS middleware policies, and defines the lifespan configuration hooks.
*   **Inputs**: Runs in response to HTTP requests via Uvicorn.
*   **Outputs**:
    *   Fires console migration logs on startup.
    *   Returns JSON payloads for registered routes.
*   **Which files import it**: None (run directly by uvicorn).
*   **Which files it imports**:
    *   `fastapi` (`FastAPI`, `CORSMiddleware`)
    *   `contextlib` (`asynccontextmanager` for lifespan hooks)
    *   `app.config` (`settings`)
    *   `app.routers` (`health`)
    *   `app.routes` (`predict`, `recommend`, `feedback`)
    *   `app.database.db` (`engine`, `Base`, `migrate_database`)
    *   `app.services.emotion_service` (`emotion_service` instance)

### 1.2 `app/config.py`
*   **Purpose**: Manages application configuration and environment variables via Pydantic BaseSettings.
*   **Inputs**: Reads environmental variables from `.env` on disk.
*   **Outputs**: Exports a singleton `settings` object containing attributes such as `database_url`, `model_path`, `vectorizer_path`, `spotify_client_id`, and `spotify_client_secret`.
*   **Which files import it**:
    *   `app/main.py`
    *   `app/database/db.py`
    *   `app/services/emotion_service.py`
    *   `scripts/populate_songs.py`
*   **Which files it imports**:
    *   `pydantic_settings` (`BaseSettings`, `SettingsConfigDict`)

### 1.3 `app/routers/health.py`
*   **Purpose**: Verification status endpoint (`GET /api/v1/health`) for checking server availability.
*   **Inputs**: None.
*   **Outputs**: Returns `{"status": "ok"}`.
*   **Which files import it**:
    *   `app/main.py`
*   **Which files it imports**:
    *   `fastapi` (`APIRouter`)

### 1.4 `app/routes/predict.py`
*   **Purpose**: Registers the `/predict` route to classify raw text inputs.
*   **Inputs**:
    *   Request body: `PredictionRequest` containing user `text`.
*   **Outputs**:
    *   Response body: `PredictionResponse` containing predicted `vibe` (string) and `confidence` score (float).
*   **Which files import it**:
    *   `app/main.py`
*   **Which files it imports**:
    *   `fastapi` (`APIRouter`, `HTTPException`, `status`)
    *   `app.schemas.request_response` (`PredictionRequest`, `PredictionResponse`)
    *   `app.services.emotion_service` (`emotion_service` instance)

### 1.5 `app/routes/recommend.py`
*   **Purpose**: Registers the `/recommend` route to generate structured track playlists.
*   **Inputs**:
    *   Request body: `RecommendationRequest` containing `moodText` and optional list of `selectedCategories`.
    *   Database connection session injected via `Depends(get_db)`.
*   **Outputs**:
    *   Response body: `RecommendationResponse` containing the classified `vibe` (string) and a list of ranked `songs` matching user filters.
*   **Which files import it**:
    *   `app/main.py`
*   **Which files it imports**:
    *   `fastapi` (`APIRouter`, `Depends`, `HTTPException`, `status`)
    *   `sqlalchemy.orm` (`Session`)
    *   `app.database.db` (`get_db`)
    *   `app.schemas.request_response` (`RecommendationRequest`, `RecommendationResponse`)
    *   `app.services.recommendation_service` (`recommendation_service` instance)

### 1.6 `app/routes/feedback.py`
*   **Purpose**: Registers the `/feedback` route to record user interactions (like/dislike) for specific songs.
*   **Inputs**:
    *   Request body: `FeedbackRequest` containing `user_id`, `song_id`, and `action` ('like' or 'dislike').
    *   Database session.
*   **Outputs**:
    *   Response body: `FeedbackResponse` indicating transaction status (`success: bool`, `message: str`).
*   **Which files import it**:
    *   `app/main.py`
*   **Which files it imports**:
    *   `fastapi` (`APIRouter`, `Depends`, `HTTPException`, `status`)
    *   `sqlalchemy.orm` (`Session`)
    *   `app.database.db` (`get_db`)
    *   `app.database.models` (`User`, `Song`, `UserFeedback`)
    *   `app.schemas.request_response` (`FeedbackRequest`, `FeedbackResponse`)

### 1.7 `app/schemas/request_response.py`
*   **Purpose**: Formats validation rules using Pydantic BaseModels for requests and responses.
*   **Inputs**: Formatted class structure mappings.
*   **Outputs**: Validated Python objects or throws HTTP 422 errors.
*   **Which files import it**:
    *   `app/routes/predict.py`
    *   `app/routes/recommend.py`
    *   `app/routes/feedback.py`
*   **Which files it imports**:
    *   `pydantic` (`BaseModel`, `Field`)
    *   `typing` (`List`, `Optional`)

---

## 2. Database Layer

### 2.1 `app/database/db.py`
*   **Purpose**: Initializes the database engine, manages database sessions, and handles custom migrations.
*   **Inputs**: Uses settings from `app/config.py`.
*   **Outputs**: Provides the database session generator (`get_db`).
*   **Which files import it**:
    *   `app/main.py`
    *   `app/routes/recommend.py`
    *   `app/routes/feedback.py`
    *   `scripts/populate_songs.py`
    *   `seed.py`
*   **Which files it imports**:
    *   `sqlite3` / `os` (for raw SQL migrations)
    *   `sqlalchemy` (`create_engine`)
    *   `sqlalchemy.orm` (`declarative_base`, `sessionmaker`)
    *   `app.config` (`settings`)

### 2.2 `app/database/models.py`
*   **Purpose**: Defines ORM database model mappings:
    *   `User`: Represents app users (stores `id`, `username`, and `feedback` relationship).
    *   `Song`: Contains track attributes (such as `spotify_track_id`, titles, artists, albums, categories, vibes, play links, and pop scores).
    *   `UserFeedback`: Tracks user actions ('like' or 'dislike') on songs, enforcing a unique constraint on `(user_id, song_id)`.
    *   `Feedback`: Legacy model referencing the `feedback` table (stores `song_id`, `feedback` action, and timestamp).
*   **Inputs**: SQLAlchemy configurations.
*   **Outputs**: Python models mapped to database tables.
*   **Which files import it**:
    *   `app/routes/feedback.py`
    *   `app/services/ranking_service.py`
    *   `app/services/recommendation_service.py`
    *   `scripts/populate_songs.py`
    *   `seed.py`
*   **Which files it imports**:
    *   `sqlalchemy` (`Column`, `Integer`, `String`, `Float`, `ForeignKey`, `UniqueConstraint`, `DateTime`)
    *   `sqlalchemy.orm` (`relationship`)
    *   `app.database.db` (`Base`)
    *   `datetime` (`datetime`)

---

## 3. Business Logic & ML Service Layers

### 3.1 `app/services/emotion_service.py`
*   **Purpose**: Loads pre-trained ML models and runs vibe classifications.
*   **Inputs**:
    *   Raw input text via `predict_vibe(text: str)`.
*   **Outputs**:
    *   A tuple containing the predicted vibe name (string) and the model's confidence score (float).
*   **Which files import it**:
    *   `app/main.py`
    *   `app/routes/predict.py`
    *   `app/services/recommendation_service.py`
*   **Which files it imports**:
    *   `os`, `pickle` (serialization loaders)
    *   `app.config` (`settings`)
    *   `app.utils.preprocessing` (`clean_text`)

### 3.2 `app/services/ranking_service.py`
*   **Purpose**: Personalized recommendation scoring. Ranks candidate songs based on user history.
*   **Inputs**:
    *   `rank_songs(db: Session, songs: List[Song], user_id: int)`: Current candidate tracks and user ID context.
*   **Outputs**:
    *   Returns a list of structured dictionaries sorted by calculated scores in descending order.
*   **Which files import it**:
    *   `app/services/recommendation_service.py`
*   **Which files it imports**:
    *   `sqlalchemy.orm` (`Session`)
    *   `app.database.models` (`Song`, `UserFeedback`)

### 3.3 `app/services/recommendation_service.py`
*   **Purpose**: Orchestrates the recommendation process. Integrates vibe prediction, candidate retrieval, database fallbacks, and personalized ranking.
*   **Inputs**:
    *   `get_recommendations(db: Session, moodText: str, categories: List[str], user_id: int)`: User ID, text expression, and selected category filters.
*   **Outputs**:
    *   A tuple containing the predicted vibe (string) and a list of ranked track dictionaries.
*   **Which files import it**:
    *   `app/routes/recommend.py`
    *   `scripts/populate_songs.py` (to import category queries dictionary)
*   **Which files it imports**:
    *   `sqlalchemy.orm` (`Session`)
    *   `app.database.models` (`Song`)
    *   `app.services.emotion_service` (`emotion_service` instance)
    *   `app.services.ranking_service` (`ranking_service` instance)

### 3.4 `app/utils/preprocessing.py`
*   **Purpose**: Utility library providing string cleaning (lowercasing, punctuation stripping, and multiple-space collapse).
*   **Inputs**: Raw text.
*   **Outputs**: Cleaned text.
*   **Which files import it**:
    *   `app/services/emotion_service.py`
*   **Which files it imports**:
    *   `re` (regex engines)

---

## 4. Seeding & Utility Scripts

### 4.1 `scripts/populate_songs.py`
*   **Purpose**: Integrates with the Spotify Web API (using Spotipy client credentials) to search for tracks matching all category-vibe keyword queries, saving new unique tracks to the database while skipping duplicates.
*   **Inputs**: Uses client credentials from environment settings.
*   **Outputs**: Fetches up to 50 tracks per category/vibe combination and saves them to the database.
*   **Which files import it**: None (run directly from terminal).
*   **Which files it imports**:
    *   `os`, `sys`, `time` (utility wrappers)
    *   `spotipy` (`Spotify`, `SpotifyClientCredentials`)
    *   `app.config` (`settings`)
    *   `app.database.db` (`SessionLocal`, `migrate_database`)
    *   `app.database.models` (`Song`)
    *   `app.services.recommendation_service` (`CATEGORY_VIBE_QUERIES` dictionary)

### 4.2 `seed.py`
*   **Purpose**: Alternative seeding script. Clears the SQLite database and populates it with a set of mock tracks and a default user (ID = 1).
*   **Inputs**: Database session.
*   **Outputs**: Populates songs and default user tables.
*   **Which files import it**: None (run directly from terminal).
*   **Which files it imports**:
    *   `os`, `sys` (path updates)
    *   `app.database.db` (`SessionLocal`, `engine`, `Base`)
    *   `app.database.models` (`Song`, `User`)
