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
        """
        Cleans text, transforms it using TF-IDF, and predicts the vibe and confidence.
        """
        if self.model is None or self.vectorizer is None:
            self.load_models()

        cleaned = clean_text(text)
        if not cleaned:
            return "romantic_yearning", 0.0

        # Transform using vectorizer
        X = self.vectorizer.transform([cleaned])

        # Predict vibe
        vibe = self.model.predict(X)[0]

        # Get prediction confidence probability
        probs = self.model.predict_proba(X)[0]
        classes = self.model.classes_
        vibe_idx = list(classes).index(vibe)
        confidence = float(probs[vibe_idx])

        return vibe, confidence


# Singleton instance
emotion_service = EmotionService()
