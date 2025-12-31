import asyncio
import os
from app.services.ingestion import process_url
from app.core.config import settings
from dotenv import load_dotenv

# Force load env envs if not loaded
load_dotenv()

async def run_test():
    print(f"Testing ETL with:")
    print(f"  - Embedding Model: {settings.EMBEDDING_MODEL}")
    print(f"  - Supabase URL: {settings.SUPABASE_URL}")
    
    # Use a small, stable URL for testing
    test_url = "https://docs.crawl4ai.com/core/simple-crawling/"
    
    print(f"\nStarting ingestion for: {test_url}")
    try:
        count = await process_url(test_url)
        print(f"\nSUCCESS! Ingested {count} chunks.")
    except Exception as e:
        print(f"\nFAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_test())
