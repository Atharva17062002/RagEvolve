import asyncio
import os
from typing import List, Dict, Any

# 1. Scraper: Crawl4AI handles modern JS-rendered docs
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

# 2. Chunker: LangChain respects Python code boundaries
from langchain_text_splitters import RecursiveCharacterTextSplitter, Language

# 3. AI & DB: Google GenAI for 3072-dim vectors & Supabase for storage
from google import genai
from google.genai import types
from supabase import create_client, Client

# Assuming your config setup from previous steps
# from app.core.config import settings
# For this script, we'll pull from environment variables directly for clarity
from dotenv import load_dotenv

load_dotenv()

# Configuration
URLS = [
    "https://docs.crawl4ai.com/core/simple-crawling/"
]

# Initialize Clients
supabase: Client = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SERVICE_KEY"))
genai_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


async def scrape_documentation(urls: List[str]) -> List[Dict[str, Any]]:
    """
    Station 1: EXTRACT
    Uses Crawl4AI to surgicaly pick content using CSS selectors.
    """
    browser_config = BrowserConfig(headless=True, verbose=True)
    # Using the .md-content selector found in httpx/MkDocs sites
    run_config = CrawlerRunConfig(
        css_selector=".md-content",
        cache_mode=CacheMode.BYPASS
    )

    async with AsyncWebCrawler(config=browser_config) as crawler:
        results = []
        for url in urls:
            result = await crawler.arun(url=url, config=run_config)
            if result.success and result.markdown:
                results.append({
                    "url": url,
                    "content": result.markdown,
                    "title": url.split("/")[-2] or "Home"
                })
                print(f"✅ Scraped: {url}")
        return results


def get_python_chunks(text: str) -> List[str]:
    """
    Station 2: TRANSFORM (Chunking)
    Language-aware splitting to keep Python functions together.
    """
    splitter = RecursiveCharacterTextSplitter.from_language(
        language=Language.PYTHON,
        chunk_size=1000,
        chunk_overlap=150
    )
    return splitter.split_text(text)


async def process_and_store(doc: Dict[str, Any]):
    """
    Station 3 & 4: EMBED & LOAD
    Generates high-dim vectors and stores them with metadata.
    """
    chunks = get_python_chunks(doc["content"])
    print(f"📦 Processing {len(chunks)} chunks for {doc['url']}...")

    for i, chunk in enumerate(chunks):
        # Generate 3072-dim embedding
        # task_type='RETRIEVAL_DOCUMENT' is critical for the storage side of RAG
        response = genai_client.models.embed_content(
            model="text-embedding-004",
            contents=chunk,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT",
                title=doc["title"]
            )
        )
        embedding = response.embeddings[0].values

        # Prepare metadata for filtering/citations
        payload = {
            "content": chunk,
            "embedding": embedding,
            "metadata": {
                "source_url": doc["url"],
                "title": doc["title"],
                "library": "httpx",
                "version": "latest",
                "chunk_index": i
            }
        }

        # Store in Supabase
        supabase.table("documents").insert(payload).execute()


async def main():
    print("🚀 Starting Documentation Ingestion...")
    docs = await scrape_documentation(URLS)

    for doc in docs:
        await process_and_store(doc)

    print("✨ All documentation has been indexed in Supabase!")


if __name__ == "__main__":
    asyncio.run(main())

