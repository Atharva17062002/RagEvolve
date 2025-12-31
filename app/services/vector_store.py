from langchain_community.vectorstores import SupabaseVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from supabase.client import create_client, Client
from app.core.config import settings
import asyncio

# Initialize Supabase Client
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)

# Initialize Embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model=settings.EMBEDDING_MODEL,
    google_api_key=settings.GOOGLE_API_KEY
)

# Initialize Vector Store
vector_store = SupabaseVectorStore(
    client=supabase,
    embedding=embeddings,
    table_name="documents",
    query_name="match_documents"
)

async def handle_incremental_ingestion(new_chunks: list, source_url: str) -> int:
    """
    Performs incremental update:
    1. Fetches hashes of existing chunks for this source.
    2. Calculates diff (Add/Delete/Skip).
    3. Adds new, deletes obsolete, leaves unchanged.
    """
    print(f"Incremental Ingestion for: {source_url} | New chunks: {len(new_chunks)}")

    # 1. Fetch existing hashes for this source_url
    try:
        response = supabase.table("documents").select("id, metadata->>content_hash").eq("metadata->>source_url", source_url).execute()
        existing_rows = response.data 
    except Exception as e:
        print(f"Error fetching existing chunks: {e}")
        existing_rows = []

    # Map Hash -> ID
    existing_hashes = {row.get("content_hash"): row.get("id") for row in existing_rows if row.get("content_hash")}
    
    # 2. Identify Changes
    new_chunks_by_hash = {chunk.metadata["content_hash"]: chunk for chunk in new_chunks}
    
    hashes_to_add = set(new_chunks_by_hash.keys()) - set(existing_hashes.keys())
    hashes_to_delete = set(existing_hashes.keys()) - set(new_chunks_by_hash.keys())
    hashes_to_skip = set(new_chunks_by_hash.keys()) & set(existing_hashes.keys())
    
    print(f"  - Add: {len(hashes_to_add)}")
    print(f"  - Delete: {len(hashes_to_delete)}")
    print(f"  - Skip: {len(hashes_to_skip)}")

    # 3. Execute Updates

    # DELETE
    if hashes_to_delete:
        ids_to_delete = [existing_hashes[h] for h in hashes_to_delete]
        try:
            supabase.table("documents").delete().in_("id", ids_to_delete).execute()
            print(f"    -> Deleted {len(ids_to_delete)} obsolete chunks.")
        except Exception as e:
            print(f"    Error checking delete: {e}")

    # ADD
    if hashes_to_add:
        chunks_to_add = [new_chunks_by_hash[h] for h in hashes_to_add]
        
        # Helper to run blocking sync call
        if hasattr(vector_store, "aadd_documents"):
            await vector_store.aadd_documents(chunks_to_add)
        else:
            await asyncio.to_thread(vector_store.add_documents, chunks_to_add)
        
        print(f"    -> Added {len(chunks_to_add)} new chunks.")

    return len(hashes_to_add)

async def search_similar_documents(query: str, k: int = 5):
    """
    Performs similarity search directly via Supabase RPC to compare against embeddings.
    Allows avoiding LangChain version incompatibilities.
    """
    # 1. Generate query embedding
    query_vector = await asyncio.to_thread(embeddings.embed_query, query)
    
    # 2. Call RPC
    params = {
        "query_embedding": query_vector,
        "match_threshold": 0.5, # Adjust as needed
        "match_count": k
    }
    
    try:
        response = supabase.rpc("match_documents", params).execute()
        return response.data # List of {id, content, metadata, similarity}
    except Exception as e:
        print(f"Error in search_similar_documents: {e}")
        raise e