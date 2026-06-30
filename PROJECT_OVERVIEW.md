# Project Overview: Mood-Based Music Recommendation System

This document provides a detailed overview of the **Mood-Based Music Recommendation System**, including its core goals, main features, target users, technology stack, directory layout, module dependencies, and code statistics.

---

## 1. Project Overview

### What the Project Does
The **Mood-Based Music Recommendation System** is a full-stack web application that curates personalized music playlists based on natural language expressions of a user's emotional state. By analyzing user-submitted text (e.g., *"I'm feeling stressed after college but want something uplifting"*), the system predicts the user's emotional "vibe" and generates a tailored selection of songs matching that vibe and the user's selected music categories.

### Project Goals
1. **Emotion-Driven Personalization**: Move beyond traditional genre or artist-based recommendations by mapping natural language mood descriptions directly to musical vibes.
2. **Hybrid Content Retrieval & Context Filtering**: Combine machine learning sentiment/emotion analysis with structured database queries (category/genre filtering) and user feedback history.
3. **Interactive Tuning**: Allow users to like or dislike recommendations to dynamically alter subsequent rankings.
4. **Seamless Integration**: Provide real-time audio previews and external direct links to Spotify for a frictionless listening experience.

### Target Users
*   **Active Music Listeners**: Users seeking soundtrack curation that matches their current emotional state without manually searching for tracks.
*   **Mood-Driven Curators**: Listeners who enjoy ambient, situational, or context-oriented playlists (e.g., studying, late-night driving, recovering from heartbreak).
*   **Music Enthusiasts**: Individuals looking to explore diverse categories (e.g., K-Pop, Bollywood, Anime, Lo-fi) within a specific mood.

### Main Features
*   **Natural Language Input**: A clean text interface where users can type freely about their mood, stress, daydreams, or plans.
*   **Live Mood Preview Chip**: Client-side keyword scanning that highlights the detected mood (with icons) as the user types.
*   **Multi-Category Filtering**: A set of interactive pills allowing users to restrict recommendations to specific music styles (e.g., Indie, Pop, Rock, Classical).
*   **Machine Learning Sentiment Classifier**: A backend ML service using a pre-trained TF-IDF vectorizer and a classification model to categorize user mood into specific emotional vibes.
*   **Intelligent Database Fallback**: A retrieval strategy that matches both category and predicted vibe, fallback-querying the category if no direct vibe match exists.
*   **Feedback Tuning & Scoring**: Dynamic adjustment of track popularity scores based on previous likes (+50) or dislikes (-100) recorded in the database.
*   **Spotify Integration**: Track metadata mapping, including album artwork, direct Spotify web page links, and track audio preview clips.
*   **Glassmorphic Responsive Design**: A high-fidelity UI optimized for desktop, tablet, and mobile views with floating animated gradient backdrops.

---

## 2. Technology Stack

The project is built on the following technologies, frameworks, and packages:

### Languages
*   **Python (v3.10+)**: Runs the FastAPI backend, database migrations, model loading, and Spotify data ingestion.
*   **JavaScript (ES6+) / JSX**: Runs the React frontend components, routing, and api communication.
*   **HTML5**: Core page structure.
*   **CSS3 (Tailwind CSS v4.3.1)**: Modern design styling, custom properties, and animations.

### Frontend Stack
*   **React (v19.2.6)**: Core UI framework.
*   **Vite (v8.0.12)**: Fast build tool and development server.
*   **React Router DOM (v7.18.0)**: Client-side routing.
*   **Axios (v1.18.0)**: HTTP request client for API consumption.
*   **@tailwindcss/vite (v4.3.1)**: PostCSS integration for Tailwind CSS v4 in the Vite environment.

### Backend Stack
*   **FastAPI (v0.116.1)**: High-performance ASGI web framework.
*   **Uvicorn (v0.35.0)**: ASGI web server implementation.
*   **Pydantic (v2.11.7)**: Strict request/response validation schemas.
*   **Pydantic-Settings**: Configuration management via environment files.
*   **Python-Dotenv (v1.1.1)**: Loads variables from `.env` files.

### Database & Storage
*   **SQLite**: Local relational database.
*   **SQLAlchemy (v2.0.41)**: Object-Relational Mapping (ORM) layer.
*   **Psycopg2-Binary (v2.9.10)**: PostgreSQL adapter (included as a dependency for production deployment flexibility).

### Machine Learning
*   **Scikit-Learn (v1.7.0)**: Powers TF-IDF feature extraction and Multinomial Naive Bayes model inference.
*   **NumPy (v2.3.1)**: Matrix calculations.
*   **Pandas (v2.3.0)**: Data loading and structures.

### External APIs
*   **Spotify Web API**: Source for track metadata, album art, audio preview URLs, and popularity scores.
*   **Spotipy (v2.26.0)**: Python wrapper client for the Spotify Web API.

---

## 3. Folder Structure

Below is the directory layout of the repository and the purpose of each folder:

```
mood_based_music_rec_sys/
├── .git/                               # Git version control files
├── Backend/                            # FastAPI backend microservice
│   ├── .cache/                         # Cache files generated by libraries (e.g., joblib/sklearn)
│   ├── .env                            # Active environment variables (git-ignored)
│   ├── .env.example                    # Template for backend environment variables
│   ├── .gitignore                      # Git-ignore rules specific to python/venv
│   ├── .venv/                          # Python virtual environment (git-ignored)
│   ├── app/                            # Core FastAPI application module
│   │   ├── __init__.py                 # Package initializer
│   │   ├── config.py                   # Environment config loader via Pydantic Settings
│   │   ├── main.py                     # Entry point, lifespan setup, and router registration
│   │   ├── database/                   # Database setup, models, and custom schema migrations
│   │   │   ├── db.py                   # DB connection engine, session generator, and migrations
│   │   │   └── models.py               # SQLAlchemy classes (Song, User, UserFeedback, Feedback)
│   │   ├── routers/                    # System health verification endpoints
│   │   │   └── health.py               # GET /api/v1/health router
│   │   ├── routes/                     # Primary functional API endpoints
│   │   │   ├── feedback.py             # User feedback like/dislike submissions router
│   │   │   ├── predict.py              # Raw mood vibe prediction router
│   │   │   └── recommend.py            # Primary recommendation logic router
│   │   ├── schemas/                    # Pydantic validation schemas
│   │   │   └── request_response.py     # Request/response validation models
│   │   ├── services/                   # Business logic layers
│   │   │   ├── emotion_service.py      # ML model loader and vibe classification logic
│   │   │   ├── ranking_service.py      # Personalization ranking logic via database checks
│   │   │   └── recommendation_service.py # Orchestrator mapping vibe + categories to tracks
│   │   └── utils/                      # Helper libraries
│   │       └── preprocessing.py        # Text cleaning/regex sanitization functions
│   ├── ml/                             # Saved ML model binaries (git-ignored/downloaded)
│   │   ├── emotion_model.pkl           # Saved Naive Bayes classifier pickle
│   │   └── tfidf_vectorizer.pkl        # Saved TF-IDF vectorizer configuration pickle
│   ├── mood_music.db                   # SQLite database file containing tracks and feedback
│   ├── requirements.txt                # List of backend python dependencies
│   ├── scripts/                        # Automated data fetching/maintenance utilities
│   │   └── populate_songs.py           # Ingestion script to query Spotify and seed SQLite DB
│   └── seed.py                         # Seeding script for baseline mock songs
├── Frontend/                           # React SPA frontend application
│   ├── dist/                           # Production build output directory (git-ignored)
│   ├── eslint.config.js                # Code style checking configuration
│   ├── index.html                      # Entry HTML file loading Vite app script
│   ├── node_modules/                   # Node package dependencies (git-ignored)
│   ├── package-lock.json               # Locked dependency tree for reproduction
│   ├── package.json                    # Scripts and dependencies configuration
│   ├── public/                         # Public static assets (e.g., favicon)
│   ├── src/                            # React application source code
│   │   ├── App.jsx                     # Root application element defining browser routes
│   │   ├── index.css                   # Custom global CSS, Tailwind theme variables, animations
│   │   ├── main.jsx                    # Dom mounter inside StrictMode
│   │   ├── api/                        # Axios api client integration layer
│   │   │   └── musicApi.js             # Calls /recommend and /feedback backend endpoints
│   │   ├── assets/                     # Static media files/images
│   │   ├── components/                 # Reusable UI widgets
│   │   │   ├── Filters.jsx             # Category multi-select pills
│   │   │   ├── MoodInput.jsx           # Natural language input & live emoji chip
│   │   │   ├── RecommendationList.jsx  # Grid organizer for song cards
│   │   │   └── SongCard.jsx            # Song info presentation, Spotify link & feedback buttons
│   │   ├── constants/                  # Constant definitions
│   │   │   └── filters.js              # Standard available music categories list
│   │   ├── pages/                      # Page views mapping to route endpoints
│   │   │   ├── Home.jsx                # Landing page view
│   │   │   └── Recommendations.jsx     # Curated tracks list page view
│   │   └── utils/                      # Helpers
│   │       └── moodDetection.js        # Keyword scans for interactive frontend emoji preview
│   └── vite.config.js                  # Vite configuration loading React & Tailwind plugins
├── dataset/                            # Placeholder for training data (empty)
└── notebook/                           # Placeholder for research notebooks (empty)
```

---

## 4. Module Dependencies

The dependency graph demonstrates how modules are integrated:

### Backend Dependency Flow
```
[app.main] 
  ├── [app.config] (settings)
  ├── [app.routers.health]
  ├── [app.routes.predict] ──> [app.services.emotion_service]
  ├── [app.routes.recommend] ──> [app.services.recommendation_service]
  │                                ├── [app.services.emotion_service] ──> [app.utils.preprocessing]
  │                                └── [app.services.ranking_service]
  ├── [app.routes.feedback]
  └── [app.database.db] ──> [app.database.models]
```
*   `app/main.py` coordinates initialization and depends on database utilities, config settings, and routers.
*   `app/services/recommendation_service.py` functions as an orchestrator. It imports `emotion_service` to run classifications, uses its database session to query candidates, and imports `ranking_service` to adjust scores based on SQL models in `app/database/models.py`.

### Frontend Dependency Flow
```
[main.jsx]
  └── [App.jsx]
        ├── [pages.Home]
        │     ├── [components.MoodInput] ──> [utils.moodDetection]
        │     ├── [components.Filters] ──> [constants.filters]
        │     └── [api.musicApi]
        └── [pages.Recommendations]
              └── [components.RecommendationList]
                    └── [components.SongCard] ──> [api.musicApi]
```
*   `App.jsx` handles routing between page components.
*   `pages/Home.jsx` drives inputs, category settings, and fetches results via `api/musicApi.js`.
*   `pages/Recommendations.jsx` receives the API results via route state and delegates rendering to `RecommendationList`, which maps items to `SongCard`.
*   `components/SongCard.jsx` handles standalone feedback submissions, updating both browser `localStorage` and calling `/feedback` through `api/musicApi.js`.

---

## 5. Code Statistics

*   **Total Directories**: 15 (excluding `.git`, `node_modules`, and `.venv`)
*   **Total Code Files**: 23 (Python, JavaScript/JSX, CSS, HTML)
*   **Major Backend Modules**:
    1.  `app.main`: Main runner.
    2.  `app.database`: Database connection and ORM tables.
    3.  `app.services`: ML prediction, personalized ranking, and query aggregation.
    4.  `app.routes`: FastAPI route definitions.
*   **Reusable Frontend Components**:
    1.  `MoodInput`: User textbox and live-match chip.
    2.  `Filters`: Category filter selector.
    3.  `SongCard`: Track presenter with audio play hooks (visual) and feedback controls.
    4.  `RecommendationList`: Grid container styling.
*   **External Services Integrated**:
    1.  **Spotify API**: Populated via `spotipy` for music catalogs, metadata, album artwork, and play links.
