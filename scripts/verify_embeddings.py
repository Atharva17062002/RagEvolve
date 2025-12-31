import os
import asyncio
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

async def test_embeddings():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY not found in env")
        return

    # Test 1: Without prefix
    model_name = "gemini-embedding-001"
    print(f"\nTesting model name: '{model_name}'...")
    try:
        embeddings = GoogleGenerativeAIEmbeddings(model=model_name, google_api_key=api_key)
        vector = embeddings.embed_query("Hello world")
        print(f"Success! Vector dimension: {len(vector)}")
    except Exception as e:
        print(f"Failed: {e}")

    # Test 2: With prefix
    model_name_prefix = "models/gemini-embedding-001"
    print(f"\nTesting model name: '{model_name_prefix}'...")
    try:
        embeddings = GoogleGenerativeAIEmbeddings(model=model_name_prefix, google_api_key=api_key)
        vector = embeddings.embed_query("Hello world")
        print(f"Success! Vector dimension: {len(vector)}")
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_embeddings())
