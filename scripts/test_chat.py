import asyncio
import os
from typing import Optional
from app.services.chat_service import chat_service
from app.core.config import settings

# Force env load
from dotenv import load_dotenv
load_dotenv()

async def test_chat_service():
    print(f"Testing Chat with Model: {settings.CHAT_MODEL}")
    
    # 1. Start a new session (simulate API)
    import uuid
    session_id = str(uuid.uuid4())
    print(f"Session ID: {session_id}")
    
    # Create session in DB (required by FK)
    from app.services.vector_store import supabase
    try:
        supabase.table("chat_sessions").insert({"id": session_id}).execute()
        print("Created session in DB.")
    except Exception as e:
        print(f"Error creating session: {e}")
        return

    # 2. Ask a question relevant to ingested data
    # We ingested "simple crawling" docs earlier
    user_query = "What is the Crawl4AI library used for?"
    print(f"\nUser: {user_query}")
    
    try:
        response = await chat_service.chat(session_id, user_query)
        print(f"\nAI: {response}")
    except Exception as e:
        print(f"Chat failed: {e}")
        import traceback
        traceback.print_exc()

    # 3. Ask a follow-up (to test history)
    follow_up = "Can I use it with Docker?"
    print(f"\nUser: {follow_up}")
    
    try:
        response = await chat_service.chat(session_id, follow_up)
        print(f"\nAI: {response}")
    except Exception as e:
        print(f"Follow-up failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_chat_service())
