from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.chat_service import chat_service

router = APIRouter()

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    response: str
    session_id: str

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        response_text = await chat_service.chat(request.session_id, request.message)
        return ChatResponse(
            response=response_text,
            session_id=request.session_id
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

class NewChatRequest(BaseModel):
    message: str

@router.post("/chat/new", response_model=ChatResponse)
async def new_chat_endpoint(request: NewChatRequest):
    """
    Convenience endpoint to start a new chat (generates session_id automatically).
    """
    import uuid
    session_id = str(uuid.uuid4())
    message = request.message
    
    # Create session entry (optional, but good for foreign keys)
    
    # Create session entry (optional, but good for foreign keys)
    from app.services.vector_store import supabase
    try:
        supabase.table("chat_sessions").insert({"id": session_id}).execute()
    except Exception as e:
        print(f"Error creating session: {e}")
        raise HTTPException(status_code=500, detail="Failed to create session")
        
    return await chat_endpoint(ChatRequest(session_id=session_id, message=message))
