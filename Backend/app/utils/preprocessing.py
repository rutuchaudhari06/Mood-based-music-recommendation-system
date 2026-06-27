import re


def clean_text(text: str) -> str:
    """
    Cleans incoming text by lowercasing, removing HTML tags, punctuation, and extra whitespaces.
    This should match the typical preprocessing logic used in NLP model training.
    """
    if not text:
        return ""
    # Lowercase
    text = text.lower()
    # Remove HTML tags if any
    text = re.sub(r'<[^>]+>', ' ', text)
    # Remove special characters/punctuation (but keep spaces and alphanumeric chars)
    text = re.sub(r'[^\w\s]', ' ', text)
    # Remove excessive whitespaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text
