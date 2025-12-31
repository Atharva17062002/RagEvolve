import asyncio
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

def inspect_data():
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_KEY")
    
    if not url or not key:
        print("Missing Supabase credentials")
        return

    supabase = create_client(url, key)
    
    # Fetch the last 5 inserted rows (assuming default sort or just taking sample)
    # Since we don't have a created_at column in the table definition I gave earlier
    # (unless user added it, or it was in the original schema), we will just fetch all.
    # Note: My proposed schema had 'crawled_at' in metadata, but table schema was:
    # id (uuid), content (text), metadata (jsonb), embedding (vector)
    
    response = supabase.table("documents").select("content, metadata").limit(5).execute()
    
    rows = response.data
    
    print(f"Found {len(rows)} rows (showing top 5):")
    print("-" * 40)
    
    for i, row in enumerate(rows):
        meta = row.get("metadata", {})
        content = row.get("content", "")
        
        print(f"Row {i+1}:")
        print(f"Metadata: {meta}")
        print(f"Content Preview (first 200 chars):")
        print(content[:200] + "..." if len(content) > 200 else content)
        print("-" * 40)

if __name__ == "__main__":
    inspect_data()
