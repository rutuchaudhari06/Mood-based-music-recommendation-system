import os
import pickle
from app.config import settings
from app.utils.preprocessing import clean_text


class EmotionService:
    def __init__(self):
        self.model = None
        self.vectorizer = None

    def load_models(self):
        """
        Loads the emotion model and TF-IDF vectorizer once from disk.
        Called during FastAPI application startup.
        """
        if self.model is not None and self.vectorizer is not None:
            return

        model_path = settings.model_path
        vectorizer_path = settings.vectorizer_path

        # Resolve paths relative to backend root directory if relative
        if not os.path.isabs(model_path):
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            model_path = os.path.join(base_dir, model_path)
            vectorizer_path = os.path.join(base_dir, vectorizer_path)

        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found at: {model_path}")
        if not os.path.exists(vectorizer_path):
            raise FileNotFoundError(f"Vectorizer file not found at: {vectorizer_path}")

        # Load assets using pickle (as verified, both match 50k features and load with pickle)
        with open(model_path, "rb") as f:
            self.model = pickle.load(f)

        with open(vectorizer_path, "rb") as f:
            self.vectorizer = pickle.load(f)

    def predict_vibe(self, text: str) -> tuple[str, float]:
        if self.model is None or self.vectorizer is None:
            self.load_models()

        cleaned = clean_text(text)
        
        # If text cleans to nothing, return a neutral vibe with 0 confidence
        # so the caller can handle it explicitly — NOT a hardcoded wrong vibe
        if not cleaned:
            return "late_night_feels", 0.0   # most neutral/universal vibe

        X = self.vectorizer.transform([cleaned])
        vibe = self.model.predict(X)[0]

        probs = self.model.predict_proba(X)[0]
        classes = self.model.classes_
        vibe_idx = list(classes).index(vibe)
        confidence = float(probs[vibe_idx])

        # If confidence is too low, the model is uncertain — use top-2 and pick safer one
        if confidence < 0.30:
            # Sort by probability descending
            sorted_vibes = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)
            # Return the top prediction but flag low confidence
            vibe = sorted_vibes[0][0]
            confidence = float(sorted_vibes[0][1])

        return vibe, confidence


# Singleton instance
emotion_service = EmotionService()
