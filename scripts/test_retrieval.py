import asyncio
import os
from dotenv import load_dotenv
from app.services.vector_store import search_similar_documents

load_dotenv()

async def test_retrieval():
    query = "How to do simple crawling?"
    print(f"Testing Retrieval for query: '{query}'")
    
    try:
        # Search via Custom RPC wrapper
        results = await search_similar_documents(query, k=3)
        
        print(f"\nFound {len(results)} results:")
        print("-" * 50)
        
        for i, doc in enumerate(results):
            # doc is a dict from Supabase RPC: {id, content, metadata, similarity}
            print(f"Result {i+1} (Similarity: {doc.get('similarity'):.4f}):")
            print(f"Metadata: {doc.get('metadata')}")
            # Show first 150 chars of content
            content = doc.get("content", "")
            snippet = content[:150].replace("\n", " ")
            print(f"Content: {snippet}...")
            print("-" * 50)
            
    except Exception as e:
        print(f"Retrieval FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_retrieval())
