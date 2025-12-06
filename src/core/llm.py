from langchain_google_genai import ChatGoogleGenerativeAI
from src.core.config import get_settings

settings = get_settings()

def get_llm(temperature: float = 0.0):
    """
    Returns a configured Gemini Flash 2.5 instance.
    """
    if not settings.GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY is not set in environment variables.")

    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=temperature,
        convert_system_message_to_human=True
    )
