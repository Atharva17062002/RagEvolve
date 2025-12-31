import asyncio
from typing import List, Dict, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.core.config import settings
from app.services.vector_store import search_similar_documents, supabase

class ChatService:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=settings.CHAT_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.3
        )
    
    async def get_chat_history(self, session_id: str) -> List[Dict]:
        """Fetch last 20 messages for context."""
        try:
            response = supabase.table("chat_messages")\
                .select("role, content")\
                .eq("session_id", session_id)\
                .order("created_at", desc=True)\
                .limit(20)\
                .execute()
            
            # Return reversed (chrono order)
            return response.data[::-1]
        except Exception as e:
            print(f"Error fetching history: {e}")
            return []

    async def save_message(self, session_id: str, role: str, content: str):
        try:
            supabase.table("chat_messages").insert({
                "session_id": session_id,
                "role": role,
                "content": content
            }).execute()
        except Exception as e:
            print(f"Error saving message: {e}")

    async def chat(self, session_id: str, message: str) -> str:
        """
        Main RAG Loop:
        1. Save User Message
        2. Retrieve Context
        3. Retrieve History
        4. Generate Answer
        5. Save AI Message
        """
        # 1. Save User Message
        await self.save_message(session_id, "user", message)
        
        # 2. Retrieve Context
        # Search for top 5 relevant chunks
        docs = await search_similar_documents(message, k=5)
        context_text = "\n\n".join([d.get('content', '') for d in docs])
        
        # 3. Retrieve History
        history_records = await self.get_chat_history(session_id)
        
        # Build LangChain Messages
        messages = []
        
        # System Prompt
        system_prompt = f"""You are an elite Python Coding Assistant specialized in providing "boilerplate" and "setup" code.
Your goal is to provide the user with the LATEST implementation patterns based on the provided context.

GUIDELINES:
1. Always implement the code in a modern, industry-standard way.
2. If the user asks for "setup", provide a file-by-file breakdown.
3. Use the Context provided below. If the context contains specific versions or APIs, STRICTLY follow them.
4. ANSWER ONLY FROM THE CONTEXT. If the answer is not in the context, state: "I cannot answer this based on the provided documentation." DO NOT use your own outside knowledge.
5. ALWAYS explicitly mention and BOLD the Library Name and Version you are using at the beginning of your response (e.g., **Library: Crawl4AI v0.7.8**).

Context:
{context_text}
"""
        messages.append(SystemMessage(content=system_prompt))
        
        # History
        for record in history_records:
            if record['role'] == 'user':
                messages.append(HumanMessage(content=record['content']))
            else:
                messages.append(AIMessage(content=record['content']))
        
        # Current Message (Already in history if we fetched it, but let's be safe/explicit if we filtered)
        # Actually, since we saved it at step 1, get_chat_history likely returned it.
        # But commonly we might just append it if we haven't re-fetched perfectly.
        # Let's check: we fetched *after* saving. So the last message in history IS the user message.
        # However, we usually separate the system prompt logic.
        
        # Let's simplify: 
        # API usually sends just the *new* message. 
        # If we rely on DB history, the prompt might just be "Respond to the last message".
        # But LangChain expects a list.
        # Ensure we don't duplicate the last message if DB fetch picked it up.
        
        if history_records and history_records[-1]['content'] == message:
            pass # Already there
        else:
            messages.append(HumanMessage(content=message))
            
        # 4. Generate
        response = await self.llm.ainvoke(messages)
        answer = response.content
        
        # Handle structured content (e.g. from Gemini 1.5/3 Pro/Flash)
        if isinstance(answer, list):
            # It comes as [{'type': 'text', 'text': '...'}]
            answer = "".join([part.get("text", "") for part in answer if part.get("type") == "text"])
        
        # 5. Save AI Message
        await self.save_message(session_id, "ai", answer)
        
        return answer

chat_service = ChatService()
