from fastapi import FastAPI

from app.core.config import settings

from app.api.v1.endpoints import etl, chat, sources
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(etl.router, prefix="/api/v1", tags=["etl"])
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(sources.router, prefix="/api/v1/sources", tags=["sources"])

# print("Google API Key:", settings.GOOGLE_API_KEY) # Don't print keys in prod logic

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.APP_NAME}!"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, port=8000)