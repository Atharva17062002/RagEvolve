from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel
from app.services.vector_store import supabase

router = APIRouter()

class SourceBase(BaseModel):
    name: str
    version: str = "latest"
    documentation_url: str
    description: Optional[str] = None
    crawl_frequency_hours: int = 24
    is_active: bool = True

class SourceCreate(SourceBase):
    pass

class SourceResponse(SourceBase):
    id: str
    last_crawled_at: Optional[str] = None
    created_at: str

@router.get("/", response_model=List[SourceResponse])
async def get_sources():
    try:
        response = supabase.table("library_sources").select("*").order("name").execute()
        return response.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", response_model=SourceResponse)
async def create_source(source: SourceCreate):
    try:
        response = supabase.table("library_sources").insert(source.dict()).execute()
        return response.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{source_id}/toggle", response_model=SourceResponse)
async def toggle_source(source_id: str):
    try:
        # Get current status
        current = supabase.table("library_sources").select("is_active").eq("id", source_id).single().execute()
        new_status = not current.data['is_active']
        
        response = supabase.table("library_sources").update({"is_active": new_status}).eq("id", source_id).execute()
        return response.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{source_id}")
async def delete_source(source_id: str):
    try:
        supabase.table("library_sources").delete().eq("id", source_id).execute()
        return {"message": "Source deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
