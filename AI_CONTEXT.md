# AI Context: Developer Reference & Specifications

This document serves as a developer reference manual for the **Mood-Based Music Recommendation System**, designed to help other AI agents quickly understand the codebase, database schemas, API models, and machine learning pipeline.

---

## 1. System Metadata & Conventions

*   **Repository Name**: `Mood-based-music-recommendation-system`
*   **Architecture Pattern**: Single-Page Application (Vite + React) communicating with a FastAPI backend.
*   **Database File**: Local SQLite database stored at `Backend/mood_music.db`.
*   **Virtual Environment**: Located at `Backend/.venv/` (Python 3.10+).
*   **Styling System**: Tailwind CSS v4.3.1 using `@theme` color mappings.
*   **Active User ID Context**: Hardcoded as `user_id = 1` across both frontend Axios requests and backend routers.

---

## 2. Database Schema Mappings

The application uses SQLAlchemy to manage tables. Below are the table structures:

### 2.1 `songs` Table
Stores track catalog metadata populated from the Spotify API:
```sql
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
);
CREATE INDEX ix_songs_id ON songs (id);
CREATE INDEX ix_songs_spotify_track_id ON songs (spotify_track_id);
CREATE INDEX ix_songs_title ON songs (title);
CREATE INDEX ix_songs_artist ON songs (artist);
CREATE INDEX ix_songs_category ON songs (category);
CREATE INDEX ix_songs_vibe ON songs (vibe);
```

### 2.2 `users` Table
Stores user profiles:
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE
);
CREATE INDEX ix_users_id ON users (id);
CREATE INDEX ix_users_username ON users (username);
```

### 2.3 `user_feedback` Table
Stores user likes and dislikes:
```sql
CREATE TABLE user_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    song_id INTEGER NOT NULL,
    action TEXT NOT NULL, -- 'like' or 'dislike'
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(song_id) REFERENCES songs(id) ON DELETE CASCADE,
    CONSTRAINT _user_song_feedback_uc UNIQUE (user_id, song_id)
);
CREATE INDEX ix_user_feedback_id ON user_feedback (id);
```

### 2.4 Legacy `feedback` Table
Unused table created during startup migration:
```sql
CREATE TABLE feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    song_id INTEGER NOT NULL,
    feedback TEXT NOT NULL, -- 'liked' or 'disliked'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(song_id) REFERENCES songs(id) ON DELETE CASCADE
);
```

---

## 3. Machine Learning Pipeline Details

*   **Classifier**: Multinomial Naive Bayes model (`ml/emotion_model.pkl`).
*   **Vectorizer**: TF-IDF Vectorizer (`ml/tfidf_vectorizer.pkl`) with a maximum vocabulary size of 50,000 features.
*   **Target Classes (Vibes)**:
    *   `romantic_yearning`
    *   `late_night_feels`
    *   `main_character_energy`
    *   `heartbreak_healing`
    *   `escapism_daydreaming`
    *   `chaotic_energy`
*   **Text Cleaning Regex**:
    ```python
    text = text.lower()
    text = re.sub(r'<[^>]+>', ' ', text)     # Remove HTML tags
    text = re.sub(r'[^\w\s]', ' ', text)      # Remove special characters
    text = re.sub(r'\s+', ' ', text).strip() # Collapse whitespaces
    ```
*   **Prediction Fallback**: If the cleaned input is empty, the system returns `("romantic_yearning", 0.0)`.

---

## 4. API Request/Response JSON Shapes

### 4.1 `/recommend`
*   **Request Schema** (`RecommendationRequest`):
    ```json
    {
      "moodText": "string",
      "selectedCategories": ["string"]
    }
    ```
*   **Response Schema** (`RecommendationResponse`):
    ```json
    {
      "vibe": "string",
      "songs": [
        {
          "id": 0,
          "title": "string",
          "artist": "string",
          "category": "string",
          "score": 0.0,
          "moodTag": "string",
          "albumCover": "string",
          "feedback": "string",
          "spotify_url": "string",
          "preview_url": "string",
          "spotify_track_id": "string",
          "duration_ms": 0,
          "album": "string"
        }
      ]
    }
    ```

### 4.2 `/feedback`
*   **Request Schema** (`FeedbackRequest`):
    ```json
    {
      "user_id": 0,
      "song_id": 0,
      "action": "string" -- 'like' or 'dislike'
    }
    ```
*   **Response Schema** (`FeedbackResponse`):
    ```json
    {
      "success": true,
      "message": "string"
    }
    ```

### 4.3 `/predict`
*   **Request Schema** (`PredictionRequest`):
    ```json
    {
      "text": "string"
    }
    ```
*   **Response Schema** (`PredictionResponse`):
    ```json
    {
      "vibe": "string",
      "confidence": 0.0
    }
    ```

---

## 5. System Logic Rules

### 5.1 Recommendation Scoring System
*   **Base Score**: The song's base score matches its `popularity_score` (0.0 to 100.0) retrieved from the database.
*   **Tuning Adjustments**:
    *   If the user liked the song (`action == "like"` in the `user_feedback` table): **`score += 50.0`**
    *   If the user disliked the song (`action == "dislike"` in the `user_feedback` table): **`score -= 100.0`**
*   **Sorting**: Songs are sorted in descending order based on their adjusted score before being returned in the API response.

### 5.2 Retrieval Fallback Strategy
1.  Query songs matching both the selected category and the predicted vibe.
2.  If no songs match, fall back to querying all songs in that category:
    ```python
    songs = db.query(Song).filter(Song.category == category, Song.vibe == vibe).all()
    if not songs:
        songs = db.query(Song).filter(Song.category == category).all()
    ```

### 5.3 Frontend Local Storage & Caching
*   To keep the UI responsive and reduce database requests, likes/dislikes are cached in the browser's local storage:
    *   **Key format**: `music-rec-feedback-[songId]` (e.g. `music-rec-feedback-14`).
    *   **Value options**: `'like'` or `'dislike'`.
*   Feedback values are checked on load to apply CSS classes (like `.song-card--liked`) before fetching the database state.

---

## 6. Implementation Notes & Warnings

1.  **Duplicate Databases**: The `Feedback` ORM model and the manual SQL script for the `feedback` table are legacy database structures. Write operations only use the `UserFeedback` ORM model and `user_feedback` table.
2.  **Unused Parameters**: The `RecommendationService.build_search_queries` method parses the `CATEGORY_VIBE_QUERIES` dictionary to generate Spotify search queries, but the returned values are not used in `fetch_recommendations`.
3.  **Authentication**: The system currently uses `user_id = 1` for all operations. If adding authentication, replace this hardcoded value with JWT session variables.
4.  **CORS**: FastAPI CORS settings are set to wildcard values (`"allow_origins=["*"]"`). Ensure these origins are restricted to trusted domains before deploying to production.
