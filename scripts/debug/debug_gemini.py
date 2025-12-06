import os
import sys
import logging
import time
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI

# Add project root to python path
sys.path.append(os.getcwd())
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from src.core.config import get_settings

def debug_gemini():
    settings = get_settings()
    print("=== Debugging Gemini API ===")
    print(f"API Key configured: {'Yes' if settings.GOOGLE_API_KEY else 'No'}")
    print(f"Generative Model: {settings.GEMINI_MODEL}")
    
    # 1. Test Embeddings
    print("\n--- Testing Embeddings (text-embedding-004) ---")
    try:
        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=settings.GOOGLE_API_KEY
        )
        text = "This is a test sentence to check the embedding API."
        print(f"Attempting to embed text: '{text}'")
        
        start = time.time()
        vector = embeddings.embed_query(text)
        duration = time.time() - start
        
        print(f"✅ Success! Vector length: {len(vector)}")
        print(f"Time taken: {duration:.2f}s")
        
    except Exception as e:
        print(f"❌ Embedding Failed:")
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {e}")

    # 2. Test Generation
    print(f"\n--- Testing Generation ({settings.GEMINI_MODEL}) ---")
    try:
        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0
        )
        prompt = "Hello, are you working?"
        print(f"Sending prompt: '{prompt}'")
        
        start = time.time()
        response = llm.invoke(prompt)
        duration = time.time() - start
        
        print(f"✅ Success! Response: {response.content}")
        print(f"Time taken: {duration:.2f}s")
        
    except Exception as e:
        print(f"❌ Generation Failed:")
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {e}")

if __name__ == "__main__":
    debug_gemini()
