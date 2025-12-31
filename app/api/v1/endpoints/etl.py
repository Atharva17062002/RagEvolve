from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.ingestion import process_url

router = APIRouter()

class CrawlRequest(BaseModel):
    url: str

@router.post("/crawl")
async def crawl_endpoint(request: CrawlRequest):
    try:
        count = await process_url(request.url)
        return {"message": f"Successfully ingested {count} chunks from {request.url}"}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
