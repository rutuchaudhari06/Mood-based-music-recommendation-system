# Environment Variables, Limitations & Improvements

This document lists environmental configurations, catalogs existing architectural limits/technical debt, and suggests future improvements.

---

## 1. Environment Variables

The application reads system-level variables from a `.env` file located in the `Backend/` directory. These values are mapped using Pydantic configurations:

| Variable Name | Required? | Default Value | Purpose |
| :--- | :---: | :--- | :--- |
| `DEBUG` | No | `False` | Enables/disables debug mode in FastAPI. |
| `DATABASE_URL` | No | `sqlite:///./mood_music.db` | Connection string for the SQLite database. |
| `SPOTIFY_CLIENT_ID` | Yes (for seeding) | `""` | Spotify Web API client identifier used by Spotipy. |
| `SPOTIFY_CLIENT_SECRET` | Yes (for seeding) | `""` | Spotify Web API developer client secret. |

---

## 2. Known Limitations & Technical Debt

### 2.1 Unfinished & Mock Features
*   **Visual-Only Play Buttons**: The play buttons on the frontend track cards (`SongCard.jsx`) do not stream audio, even though the database records contain `preview_url` fields. They are currently mock buttons.
*   **Static User Identity**: Both frontend Axios requests and backend routers hardcode `user_id = 1` for all transactions. The application does not support multiple user profiles or authentication sessions.

### 2.2 Duplicated Code & Database Tables
*   **Duplicate Feedback Schemas**:
    *   `models.py` contains two feedback tables: `user_feedback` (mapped to `UserFeedback` ORM model) and `feedback` (mapped to `Feedback` ORM model).
    *   The `migrate_database` method in `db.py` contains raw SQL to manually build the `feedback` table.
    *   However, the active endpoint (`app/routes/feedback.py`) and services read and write only to the `UserFeedback` model (mapped to the `user_feedback` table).
    *   The `Feedback` model and the `feedback` table remain unused, representing legacy schema overhead.

### 2.3 Inefficient Logic & Code Issues
*   **Unused Search Queries**:
    *   In `RecommendationService.get_recommendations`, the engine calls `self.build_search_queries(vibe, categories)`.
    *   This parses matching search phrases from the `CATEGORY_VIBE_QUERIES` dictionary.
    *   The generated query strings are passed to `self.fetch_recommendations(db, queries, categories, vibe)`, but this method does not use the `queries` parameter. It queries tracks by matching vibe strings directly in SQL, meaning the search queries dictionary and calculation are unused in the active recommendation path.
*   **Category Fallback Query Load**:
    *   If no tracks match the combination of `category` and `vibe` in the database, the fallback logic fetches **all** songs in that category: `db.query(Song).filter(Song.category == category).all()`.
    *   If a category contains thousands of entries, loading them all into memory to run sorting represents a potential performance bottleneck.

### 2.4 Missing Validation
*   **Empty Category Selection**: If a user submits a recommendation request with an empty list of categories, the backend returns an empty songs array without raising an validation error or providing a fallback (such as returning generic trending songs).

### 2.5 Scalability Concerns
*   **SQLite Locking**: As a file-based system, SQLite locks the entire database during write operations, which can lead to database timeouts or locking conflicts under high concurrent loads when users submit likes or dislikes.

### 2.6 Security Issues
*   **Wildcard CORS Policies**:
    *   The server uses wildcard origin headers (`allow_origins=["*"]`) in `app/main.py`.
    *   While convenient for development, allowing requests from any origin is a security risk for state-changing routes like `/feedback`.
*   **Exposure of API Secrets**:
    *   The `.env` file contains credentials in plain text. For production deployments, these secrets should be loaded from secure storage (e.g. AWS Secrets Manager, HashiCorp Vault).

---

## 3. Future Improvement Opportunities

The following improvements could be made to the codebase without modifying the core system architecture:

1.  **Activate Audio Previews**:
    *   Integrate HTML5 Audio elements into `SongCard.jsx` to play the 30-second audio streams using the Spotify `preview_url` property.
2.  **Add User Authentication**:
    *   Replace the hardcoded `user_id = 1` structure with JWT (JSON Web Token) authentication and user signup/login pages.
3.  **Upgrade the Recommendation Engine**:
    *   Replace category fallback loops with content-based cosine similarity filters.
    *   Extract audio features (e.g. valence, energy, danceability) from the Spotify API to calculate distance vectors, improving recommendation relevance.
4.  **Database Migration to PostgreSQL**:
    *   Update `DATABASE_URL` in production to point to a PostgreSQL instance, resolving SQLite transaction locking issues.
5.  **Clean up Legacy Database Elements**:
    *   Remove the unused `Feedback` model from `models.py` and delete the manual raw SQL feedback table logic from `db.py`.
6.  **Secure CORS Configuration**:
    *   Restructure origin controls in `app/main.py` to only allow requests from explicit, trusted domain lists.
