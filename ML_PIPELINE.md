# Machine Learning Pipeline

This document explains the Machine Learning (ML) pipeline utilized in the **Mood-Based Music Recommendation System**, detailing model files, preprocessing steps, feature vectors, inference logic, and recommendation mappings.

---

## 1. Pipeline Architecture & Sequence

The ML pipeline processes raw, natural language user input and outputs an emotional classification (or "vibe") along with a confidence score:

```
[Raw User Input Text]
        │
        ▼ (re.sub / lower)
[1. Text Preprocessing (clean_text)]
        │
        ▼ (.transform)
[2. Feature Extraction (TF-IDF Vectorizer)]
        │
        ▼ (.predict / .predict_proba)
[3. Vibe Classification & Confidence Check]
        │
        ▼ (Query Construction)
[4. Category & Vibe Database Retrieval]
        │
        ▼ (SQL Adjustments + Sorting)
[5. Personalized Recommendation Output]
```

---

## 2. Pipeline Stages

### Stage 1: Text Preprocessing
*   **Module**: `app/utils/preprocessing.py` -> `clean_text(text: str)`
*   **Logic**:
    1.  **Lowercasing**: The input is converted to lowercase to match the vectorizer vocabulary.
    2.  **HTML Removal**: Simple regular expressions (`r'<[^>]+>'`) strip HTML tags if any are passed.
    3.  **Punctuation Stripping**: Non-alphanumeric and non-space characters (`r'[^\w\s]'`) are removed, replacing them with a single space.
    4.  **Whitespace Collapsing**: Multi-character spaces (`r'\s+'`) are collapsed into a single space, and leading/trailing spaces are trimmed.
    5.  **Null Guard**: If the cleaned output is empty, the system returns a fallback vibe of `"romantic_yearning"` with a confidence score of `0.0`.

### Stage 2: Feature Extraction (TF-IDF Vectorizer)
*   **Binary File**: `Backend/ml/tfidf_vectorizer.pkl` (approx. 1.96 MB)
*   **Concept**: Term Frequency-Inverse Document Frequency (TF-IDF).
*   **Execution**:
    *   The saved vectorizer maps preprocessed text tokens to a pre-defined feature space (typically limited to 50,000 dimensions for memory efficiency).
    *   The raw string is converted to a sparse coordinate matrix of word frequencies weighted by their rarity across the training corpus.
    *   **Inference Call**: `X = self.vectorizer.transform([cleaned_text])`

### Stage 3: Vibe Classification (Predictor Model)
*   **Binary File**: `Backend/ml/emotion_model.pkl` (approx. 2.40 MB)
*   **Algorithm**: Multinomial Naive Bayes (MultinomialNB) classifier.
*   **Target Classes (Vibes)**:
    1.  `romantic_yearning` (Emoji: 💌)
    2.  `late_night_feels` (Emoji: 🌙)
    3.  `main_character_energy` (Emoji: 🔥)
    4.  `heartbreak_healing` (Emoji: 💔)
    5.  `escapism_daydreaming` (Emoji: ☁️)
    6.  `chaotic_energy` (Emoji: ⚡)
*   **Execution**:
    1.  **Vibe Prediction**: The model predicts the target class index using the sparse TF-IDF matrix:
        ```python
        vibe = self.model.predict(X)[0]
        ```
    2.  **Confidence Score Extraction**: The model calculates probability distributions across all categories:
        ```python
        probs = self.model.predict_proba(X)[0]
        classes = self.model.classes_
        vibe_idx = list(classes).index(vibe)
        confidence = float(probs[vibe_idx])
        ```
        This confidence represents the classification certainty of the model.

### Stage 4: Recommendation Generation
*   **Module**: `app/services/recommendation_service.py`
*   **Data Matching**:
    *   The predicted vibe is mapped against selected genres/categories.
    *   Database query blocks execute candidate lookups:
        ```python
        songs = db.query(Song).filter(Song.category == category, Song.vibe == vibe).all()
        ```
    *   **Fallback Strategy**: If a category has no songs matching the predicted vibe, the service queries all songs in that category (generic category matching) to avoid returning an empty list:
        ```python
        if not songs:
            songs = db.query(Song).filter(Song.category == category).all()
        ```
    *   **Personalized Tuning**: The retrieved tracks are sent to `ranking_service.py`, which boosts or demotes tracks based on the user's feedback history (recorded in the `user_feedback` table), returning the final ordered list to the API router.
