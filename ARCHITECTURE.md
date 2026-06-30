# Architecture: Mood-Based Music Recommendation System

This document explains the overall system architecture, component hierarchies, and structural diagrams for the **Mood-Based Music Recommendation System**.

---

## 1. System Architecture

The application follows a decoupled client-server architecture:

```mermaid
graph TD
    subgraph Frontend [React SPA - Vite]
        UI[React Components]
        State[Local / Page State]
        Client[Axios Client]
    end

    subgraph Backend [FastAPI Service]
        Main[Lifespan / Main Router]
        RouteRec[recommend Route]
        RouteFeed[feedback Route]
        RoutePred[predict Route]
        ServiceML[EmotionService - ML]
        ServiceRank[RankingService]
        ServiceRec[RecommendationService]
    end

    subgraph Storage [Database & Filesystem]
        DB[(SQLite DB)]
        ModelFile[emotion_model.pkl]
        VecFile[tfidf_vectorizer.pkl]
    end

    subgraph External [External APIs]
        SpotifyAPI[Spotify Web API]
    end

    %% Interactions
    UI <--> State
    UI ── Sends Requests ──> Client
    Client ── HTTP Requests ──> Main
    
    Main ── Coordinates ──> RouteRec
    Main ── Coordinates ──> RouteFeed
    Main ── Coordinates ──> RoutePred

    RoutePred ── Runs Inference ──> ServiceML
    RouteRec ── Orchestrates ──> ServiceRec
    RouteFeed ── Writes Feedback ──> DB

    ServiceRec ── Calls ──> ServiceML
    ServiceRec ── Queries Candidates ──> DB
    ServiceRec ── Ranks Results ──> ServiceRank
    
    ServiceRank ── Checks History ──> DB
    ServiceML ── Loads ──> ModelFile
    ServiceML ── Loads ──> VecFile

    %% External Seeding
    PopScript[populate_songs.py] ── Seeds Data ──> DB
    PopScript ── Queries Catalog ──> SpotifyAPI
```

### 1.1 Frontend Architecture
*   **Single-Page Application (SPA)**: Built using React and Vite, running entirely client-side.
*   **Routing**: Managed by React Router DOM using client-side routing.
*   **Styling & UI**: Tailwind CSS v4 provides styling. It uses HSL/hex customized CSS variables for design consistency, animated gradient orbs, glassmorphism panels, and interactive hover feedback.
*   **API Broker**: Axios is configured with base URLs and timeouts.

### 1.2 Backend Architecture
*   **FastAPI Web Framework**: A lightweight, asynchronous Python REST API built on Starlette and Pydantic.
*   **Lifespan Management**: Automatically triggers SQLite checks, applies database schema migrations, and loads pickled machine learning models into memory at application startup, avoiding overhead on individual requests.
*   **Middleware**: CORS middleware allows cross-origin requests from the React frontend running on local/network ports.

### 1.3 Database Architecture
*   **Relational Storage**: Uses SQLite (local file `mood_music.db`) for lightweight, serverless persistence.
*   **ORM Layer**: SQLAlchemy abstracts table definitions, sessions, and transaction rollbacks.
*   **Startup Migrations**: Custom python scripting intercepts database initializers. If columns like `spotify_track_id` are absent in the SQLite schema, the system executes an alter-rename-copy migration, index builds, and tables setup.

### 1.4 Machine Learning Engine
*   **Model Representation**: Persisted as raw serialization pickles (`tfidf_vectorizer.pkl` and `emotion_model.pkl`).
*   **Inference Model**: Multinomial Naive Bayes classifier processing TF-IDF vectors representing preprocessed tokens.

### 1.5 Configuration Management
*   **Pydantic BaseSettings**: Standardizes settings by reading and validating key-value pairs from a `.env` file (e.g. `DEBUG`, `DATABASE_URL`, `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`) with clean defaults.

### 1.6 Asset Pipeline
*   **Local Assets**: Simple static assets (favicons, CSS rules, React markup).
*   **Dynamic Assets**: Track graphics, audio files, and track links fetched dynamically from the Spotify catalog and referenced via external URLs in the SQLite database.

---

## 2. Component Hierarchy & Interaction

The React application structure is structured as follows:

```mermaid
graph TD
    App[App.jsx]
    Home[pages/Home.jsx]
    Recs[pages/Recommendations.jsx]
    MoodInput[components/MoodInput.jsx]
    Filters[components/Filters.jsx]
    RecList[components/RecommendationList.jsx]
    SongCard[components/SongCard.jsx]

    App ── Routes to ──> Home
    App ── Routes to ──> Recs

    Home ── Renders ──> MoodInput
    Home ── Renders ──> Filters

    Recs ── Renders ──> RecList
    RecList ── Map/Loop Renders ──> SongCard
```

### Component Details & Interaction Patterns

#### 1. `App` ([App.jsx](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Frontend/src/App.jsx))
*   **Role**: Root router component.
*   **Responsibilities**: Registers the `BrowserRouter` container and binds `/` to `Home` and `/recommendations` to `Recommendations`.
*   **Interactions**: Mounts page elements.

#### 2. `Home` ([Home.jsx](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Frontend/src/pages/Home.jsx))
*   **Role**: Landing and inputs page.
*   **Responsibilities**:
    *   Maintains state for the text input and selected category array.
    *   Triggers the API request to the backend.
    *   Coordinates navigation, passing API response payloads to the `/recommendations` route state.
*   **Interactions**: Passes down mood strings, category lists, and update callbacks to children (`MoodInput`, `Filters`).

#### 3. `MoodInput` ([MoodInput.jsx](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Frontend/src/components/MoodInput.jsx))
*   **Role**: Natural language text gatherer.
*   **Responsibilities**:
    *   Renders a textarea.
    *   Calculates a live mood classification and emoji using local keyword scanning helper routines.
*   **Interactions**: Updates state in `Home` on change.

#### 4. `Filters` ([Filters.jsx](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Frontend/src/components/Filters.jsx))
*   **Role**: Category multi-select grid.
*   **Responsibilities**: Renders selection pills for available genres/styles (e.g., Chill, Pop, Metal).
*   **Interactions**: Appends/removes items from selected category states in `Home`.

#### 5. `Recommendations` ([Recommendations.jsx](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Frontend/src/pages/Recommendations.jsx))
*   **Role**: Results page view.
*   **Responsibilities**:
    *   Extracts recommendations data, input text, and predicted vibe details from route state.
    *   Displays appropriate empty-state views (e.g., if loaded directly without search parameters, or if no tracks matched filters).
*   **Interactions**: Renders the `RecommendationList` grid and provides back navigation buttons.

#### 6. `RecommendationList` ([RecommendationList.jsx](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Frontend/src/components/RecommendationList.jsx))
*   **Role**: Layout coordinator.
*   **Responsibilities**: Maps the tracks array to individual cards in a responsive grid.
*   **Interactions**: Instantiates multiple `SongCard` elements.

#### 7. `SongCard` ([SongCard.jsx](file:///c:/Users/rutuc/OneDrive/Desktop/projects/mood_based_music_rec_sys/Frontend/src/components/SongCard.jsx))
*   **Role**: Track detail drawer & tuning panel.
*   **Responsibilities**:
    *   Renders track cover images, titles, artists, and tag badges.
    *   Manages local feedback status (liked/disliked), caching selections in `localStorage` to preserve UI style themes.
    *   Fires API requests to update user ratings in the backend.
*   **Interactions**: Communicates directly with backend APIs via Axios wrapper modules on like/dislike clicks. Renders a clickable link redirecting the user to Spotify search for the corresponding track.
