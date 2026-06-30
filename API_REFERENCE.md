# API Reference

This document provides technical documentation for all HTTP endpoints exposed by the **Mood-Based Music Recommendation API**.

---

## 1. Summary of Endpoints

| URL Path | HTTP Method | Tags / Description | File Definition |
| :--- | :---: | :--- | :--- |
| `/` | `GET` | Welcome message | [app/main.py](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Backend/app/main.py) |
| `/api/v1/health` | `GET` | Service status verification | [app/routers/health.py](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Backend/app/routers/health.py) |
| `/predict` | `POST` | Vibe classification classifier | [app/routes/predict.py](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Backend/app/routes/predict.py) |
| `/recommend` | `POST` | Music playlist generator | [app/routes/recommend.py](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Backend/app/routes/recommend.py) |
| `/feedback` | `POST` | Personalization adjustments | [app/routes/feedback.py](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Backend/app/routes/feedback.py) |

---

## 2. Endpoint Details

### 2.1 Root Greeting
*   **Endpoint**: `/`
*   **Method**: `GET`
*   **Description**: Simple check endpoint returning the API name.
*   **Request Body**: None.
*   **Success Response** (HTTP 200 OK):
    ```json
    {
      "message": "Mood-Based Music Recommendation API"
    }
    ```

### 2.2 Health Check
*   **Endpoint**: `/api/v1/health`
*   **Method**: `GET`
*   **Description**: Verifies the web server is running. Used by monitoring tools.
*   **Request Body**: None.
*   **Success Response** (HTTP 200 OK):
    ```json
    {
      "status": "ok"
    }
    ```

### 2.3 Predict Mood Vibe
*   **Endpoint**: `/predict`
*   **Method**: `POST`
*   **Description**: Classifies text input to identify emotional vibe labels and prediction confidence.
*   **Request Body**: `PredictionRequest`
    ```json
    {
      "text": "I feel so happy today and full of life"
    }
    ```
*   **Success Response** (HTTP 200 OK): `PredictionResponse`
    ```json
    {
      "vibe": "main_character_energy",
      "confidence": 0.875
    }
    ```
*   **Error Responses**:
    *   `500 Internal Server Error`: Returned if model loading or class extraction fails.

### 2.4 Get Song Recommendations
*   **Endpoint**: `/recommend`
*   **Method**: `POST`
*   **Description**: Predicts mood vibe and retrieves a list of category-matched tracks ranked by popularity and user likes/dislikes.
*   **Request Body**: `RecommendationRequest`
    ```json
    {
      "moodText": "I'm feeling down and need some quiet acoustic music",
      "selectedCategories": ["Indie", "Folk & Acoustic"]
    }
    ```
*   **Success Response** (HTTP 200 OK): `RecommendationResponse`
    ```json
    {
      "vibe": "heartbreak_healing",
      "songs": [
        {
          "id": 14,
          "title": "Valamiya",
          "artist": "Jigar Saraiya",
          "category": "Indie",
          "score": 135.0,
          "moodTag": "romantic_yearning",
          "albumCover": "https://i.scdn.co/image/ab67616d0000b273ecb15e219777174db8a329c0",
          "feedback": "like",
          "spotify_url": "https://open.spotify.com/track/4A55H3322...",
          "preview_url": "https://p.scdn.co/mp3-preview/...",
          "spotify_track_id": "4A55H3322...",
          "duration_ms": 210000,
          "album": "Valamiya Single"
        }
      ]
    }
    ```
*   **Error Responses**:
    *   `500 Internal Server Error`: Returned if database connection fails or the recommendation loop errors out.

### 2.5 Submit User Feedback
*   **Endpoint**: `/feedback`
*   **Method**: `POST`
*   **Description**: Records user action (like/dislike) for a song to adjust future recommendations. Automatically creates the user profile if the provided `user_id` does not exist.
*   **Request Body**: `FeedbackRequest`
    ```json
    {
      "user_id": 1,
      "song_id": 14,
      "action": "like"
    }
    ```
*   **Success Response** (HTTP 200 OK): `FeedbackResponse`
    ```json
    {
      "success": true,
      "message": "Feedback recorded successfully"
    }
    ```
*   **Error Responses**:
    *   `404 Not Found`: Song ID does not exist in the database.
    *   `500 Internal Server Error`: SQLite write failures.
