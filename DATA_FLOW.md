# Application Lifecycle & Data Flows

This document details the operational lifecycle, data flow sequences, and trace execution paths for the **Mood-Based Music Recommendation System**.

---

## 1. Application Lifecycle Flow

Here is the step-by-step process of what happens across the entire stack during key events:

```
[Server & Client Start]
        │
        ▼
[Lifespan Startup: Run Migrations & Load Pickle Models]
        │
        ▼
[Frontend Render: Main / App Routes to Home Page]
        │
        ▼
[User Keystrokes: Live Regex/Keyword Mood Scanning]
        │
        ▼
[Press "Get Recommendations" -> API Post to /recommend]
        │
        ▼
[Backend Intercept: Run ML Classifier & DB Fetch & User Rank Adjustments]
        │
        ▼
[Return Payload -> React Route Transition & Songs Grid Draw]
```

### 1.1 Application Starts
1.  The developer runs Uvicorn: `uvicorn app.main:app --reload`.
2.  FastAPI triggers the `@asynccontextmanager` hook defined in `app/main.py` -> `lifespan(app)`.
3.  The lifecycle hook calls `migrate_database()` inside `app/database/db.py`.
    *   This routine checks the local SQLite database (`mood_music.db`).
    *   If the database exists but the `songs` schema lacks the `spotify_track_id` column, it performs a migration: copies existing data to a temporary schema, alters the table, and adds the required column.
    *   It verifies the existence of the `feedback` table and creates it if missing.
4.  The lifecycle hook executes `Base.metadata.create_all(bind=engine)`, creating any missing tables (like `users` and `user_feedback`) mapped in `app/database/models.py`.
5.  The lifespan manager executes `emotion_service.load_models()`.
    *   This loads `ml/emotion_model.pkl` and `ml/tfidf_vectorizer.pkl` using `pickle.load()`.
    *   The models are cached in memory as singleton attributes to ensure fast inference on subsequent requests.
6.  The backend server logs `Application startup complete` and starts listening on port 8000.

### 1.2 Frontend Loads
1.  The developer runs the frontend build/dev script: `npm run dev`.
2.  Vite compiles React assets, processes Tailwind CSS stylesheets, and mounts `index.html`.
3.  The browser accesses `http://localhost:5173/`, loading `index.html` which executes `src/main.jsx`.
4.  `main.jsx` initializes React inside `<StrictMode>` and mounts the `<App />` component.
5.  `App.jsx` evaluates the active URL route. Since the route is `/`, it renders the `<Home />` page view.

### 1.3 User Enters Input
1.  The user types in the textarea within the `<MoodInput />` component.
2.  Every keystroke updates the `moodText` state variable in `Home.jsx`.
3.  The state update triggers a re-render of `<MoodInput />`.
4.  `detectMood` scans the updated text against a pre-defined set of keywords:
    *   If a keyword matches (e.g., *"lonely"* matches the *Heartbreak & Healing* list), it renders a mood preview badge containing the corresponding emoji and label.

### 1.4 User Presses "Get Recommendations"
1.  The user clicks the **Get Recommendations** button, triggering `handleGetRecommendations()` in `Home.jsx`.
2.  The UI sets `isLoading = true`, showing a spinner and updating the button text to *"Finding your vibe..."*.
3.  It calls `getRecommendations` from `src/api/musicApi.js`, passing the payload `{ moodText, selectedCategories }`.
4.  Axios serializes the data to JSON and dispatches a POST request to `http://localhost:8000/recommend`.

### 1.5 Backend Receives Request
1.  FastAPI intercepts the POST request at the `/recommend` endpoint in `app/routes/recommend.py`.
2.  Pydantic validates the request body using `RecommendationRequest` schema rules.
3.  The endpoint calls `recommendation_service.get_recommendations(db, moodText, categories, user_id=1)`.

### 1.6 ML Model Runs
1.  `recommendation_service` forwards the user text to `emotion_service.predict_vibe(text)`.
2.  The text is cleaned via `clean_text` in `app/utils/preprocessing.py`.
3.  The cleaned string is transformed into a numeric sparse matrix using the cached TF-IDF vectorizer.
4.  The Naive Bayes model runs prediction on the matrix, returning the predicted emotional vibe class and its confidence score.

### 1.7 Recommendation Engine Executes
1.  The service constructs search queries mapped to the predicted vibe and selected categories.
2.  It retrieves candidate songs from the database:
    *   It queries the `songs` table matching the category and vibe.
    *   **Fallback**: If no songs match both the category and vibe, it falls back to querying all songs in that category to ensure the user receives results.
3.  `recommendation_service` calls `ranking_service.rank_songs(db, songs, user_id=1)`.
    *   The service queries the `user_feedback` table for the user's feedback history.
    *   It adjusts the base `popularity_score` of each track: adding `50.0` points for liked tracks and subtracting `100.0` points for disliked tracks.
    *   It returns the list of candidate tracks sorted by the adjusted scores in descending order.

### 1.8 Response is Returned
1.  The server packages the predicted vibe and ranked songs into a `RecommendationResponse` object.
2.  FastAPI serializes the object to JSON and returns an HTTP 200 response to the client.

### 1.9 UI Updates & Navigates
1.  The Axios promise resolves in `Home.jsx`.
2.  `Home.jsx` calls `navigate('/recommendations', { state: { songs, moodText, detectedMood, selectedCategories } })` to change the route.
3.  `Recommendations.jsx` loads and reads the state using `useLocation()`.
4.  The component renders the `<RecommendationList />` grid, displaying the curated tracks using individual `<SongCard />` elements.
5.  `Home.jsx` resets `isLoading = false`, hiding the loading state.

---

## 2. Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as User
    participant FE as React Frontend
    participant BE as FastAPI Backend
    participant DB as SQLite Database
    participant ML as Naive Bayes Model

    User->>FE: Enters mood text and clicks "Get Recommendations"
    FE->>BE: POST /recommend (moodText, categories)
    Note over BE: Pydantic validates payload schema
    BE->>ML: predict_vibe(moodText)
    Note over ML: Cleans text & transforms via TF-IDF
    ML-->>BE: Returns predicted vibe and confidence
    BE->>DB: Query songs (category & vibe)
    alt No direct matches found
        BE->>DB: Fallback: Query all songs in category
    end
    DB-->>BE: Return candidate songs list
    BE->>DB: Query user feedback history
    DB-->>BE: Return user feedback history
    Note over BE: Adjust popularity scores based on feedback & sort tracks
    BE-->>FE: Return RecommendationResponse JSON
    FE->>User: Route transition -> Render ranked song grid
```

---

## 3. Data Flow Diagram

The diagram below visualizes how data transitions through the application layers:

```
[User Input Text + Selected Categories]
                 │
                 ▼ (React State Hooks)
          [pages/Home.jsx]
                 │
                 ▼ (JSON API POST)
         [routes/recommend.py]
                 │
                 ▼ (get_recommendations)
    [services/recommendation_service.py] ──> [services/emotion_service.py] ──> [utils/preprocessing.py]
                 │                                       │ (Return vibe name)
                 ▼ (Retrieve Candidate Songs)            ▼
        [database/models.py] <───────────────────────────┘
                 │
                 ▼ (Forward Candidates)
       [services/ranking_service.py] <──────> [user_feedback DB Table]
                 │                              (Apply likes +50 / dislikes -100)
                 ▼ (Sorted Array Response)
          [pages/Home.jsx]
                 │
                 ▼ (Route Transition State)
    [pages/Recommendations.jsx]
                 │
                 ▼ (Props Delegation)
     [components/SongCard.jsx] ──> Render UI Grid
```

---

## 4. Complete Execution Walkthrough

This trace details the execution flow from server startup to database seeding and recommendation delivery:

```
Step 1: Process Startup
----------------------
uvicorn app.main:app
└─ app/main.py execution starts.
   └─ lifespan manager starts.
      ├─ db.py -> migrate_database()
      │  └─ connect to sqlite database file.
      │  └─ check if column `spotify_track_id` exists in table `songs`.
      │     └─ if yes, skip table restructuring.
      │  └─ check if table `feedback` exists in sqlite_master.
      │     └─ if yes, skip creating table `feedback`.
      ├─ models.py maps declarative definitions.
      │  └─ db.py -> Base.metadata.create_all(bind=engine)
      │     └─ issues 'CREATE TABLE IF NOT EXISTS' queries for `users` and `user_feedback`.
      └─ emotion_service.py -> load_models()
         ├─ open("ml/tfidf_vectorizer.pkl", "rb") -> pickle.load() into memory.
         └─ open("ml/emotion_model.pkl", "rb") -> pickle.load() into memory.

Step 2: Database Catalog Seeding
--------------------------------
python scripts/populate_songs.py
└─ script execution starts.
   └─ read CATEGORY_VIBE_QUERIES mapping.
      └─ loop through combinations: Category: 'Pop', Vibe: 'romantic_yearning', Query: 'pop romantic love sweet...'
         └─ sp.search(q='pop romantic love sweet...', type='track', limit=10)
            └─ extract track metadata, URL, preview audio, artwork URL, and popularity score.
            └─ check if track ID already exists in the local database.
            └─ if new, insert track record into table `songs`.

Step 3: User Request Process Flow
---------------------------------
1. User enters text: "I'm heartbroken and feeling lonely"
   └─ MoodInput.jsx onChange updates `moodText` state.
   └─ detectMood("I'm heartbroken and feeling lonely") matches keyword "heartbreak".
      └─ UI renders mood preview badge: 💔 Heartbreak & Healing.
2. User selects category 'Indie' and clicks "Get Recommendations".
   └─ Home.jsx calls api/musicApi.js -> getRecommendations()
      └─ Axios HTTP request sent: POST /recommend {"moodText": "I'm heartbroken...", "selectedCategories": ["Indie"]}
3. FastAPI backend intercepts request.
   └─ routes/recommend.py -> get_song_recommendations()
      └─ recommendation_service.py -> get_recommendations()
         ├─ emotion_service.predict_vibe("I'm heartbroken...")
         │  ├─ preprocessing.py -> clean_text("I'm heartbroken...") -> "i m heartbroken and feeling lonely"
         │  ├─ tfidf_vectorizer.transform(["i m heartbroken and feeling lonely"]) -> sparse vector X.
         │  ├─ model.predict(X)[0] -> "heartbreak_healing"
         │  └─ model.predict_proba(X)[0] -> class probabilities list -> confidence score: 0.92.
         ├─ retrieve candidates: Query database for category 'Indie' and vibe 'heartbreak_healing'.
         │  └─ SELECT * FROM songs WHERE category = 'Indie' AND vibe = 'heartbreak_healing';
         │     └─ if matches are returned, use those songs.
         └─ ranking_service.rank_songs(songs, user_id=1)
            ├─ SELECT * FROM user_feedback WHERE user_id = 1;
            │  └─ map song IDs to recorded feedback actions (e.g. song 14 -> 'like').
            ├─ loop through candidates:
            │  ├─ Song "Ishq" (ID 15, Pop Score 88.0): No feedback -> final score = 88.0
            │  └─ Song "Valamiya" (ID 14, Pop Score 85.0): Feedback 'like' -> final score = 85.0 + 50.0 = 135.0
            └─ sort candidates by final score: ["Valamiya" (135.0), "Ishq" (88.0)]
4. JSON payload is returned to the client:
   └─ {"vibe": "heartbreak_healing", "songs": [...]}
5. React Frontend receives response:
   └─ Home.jsx calls navigate('/recommendations', { state: { songs, ... } })
   └─ Recommendations.jsx reads route state and renders `<RecommendationList songs={songs} />`.
   └─ Individual `<SongCard />` components are mounted, rendering cover images, play buttons, and feedback controls.
```
