from langdetect import detect
import re

# Простая модерация: фильтр спама/бранных слов
BAD_WORDS = ["дурак", "тупой", "лох", "fuck", "shit"]
SPAM_PATTERNS = [r"(http[s]?://\S+)", r"подписывайся", r"купи"]

def moderate_comment(text: str) -> bool:
    """
    Проверка комментария на нежелательный контент (True = нарушает правила)
    """
    text_lower = text.lower()
    if any(word in text_lower for word in BAD_WORDS):
        return True
    for pattern in SPAM_PATTERNS:
        if re.search(pattern, text_lower):
            return True
    return False


def detect_language(text: str) -> str:
    """
    Определение языка комментария (русский/казахский/другой)
    """
    try:
        lang = detect(text)
        if lang == "ru":
            return "russian"
        elif lang == "kk":
            return "kazakh"
        else:
            return lang
    except:
        return "unknown"


def classify_type(text: str) -> str:
    """
    Определение типа комментария: вопрос, отзыв, жалоба, благодарность
    """
    text_lower = text.lower()

    if "?" in text_lower:
        return "question"
    if any(word in text_lower for word in ["спасибо", "рахмет", "благодарю"]):
        return "gratitude"
    if any(word in text_lower for word in ["плохо", "ужас", "недоволен", "жалу", "жаман"]):
        return "complaint"
    if any(word in text_lower for word in ["хорошо", "отлично", "понравилось", "керемет"]):
        return "review"

    return "other"


def classify_sentiment(text: str) -> str:
    """
    Классификация тональности: позитивная, негативная, нейтральная
    """
    positive_words = ["хорошо", "отлично", "супер", "керемет", "love", "like"]
    negative_words = ["плохо", "ужас", "hate", "нравится", "жаман"]

    text_lower = text.lower()
    if any(word in text_lower for word in positive_words):
        return "positive"
    if any(word in text_lower for word in negative_words):
        return "negative"
    return "neutral"
