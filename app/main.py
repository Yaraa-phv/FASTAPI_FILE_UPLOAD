from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import settings
from app.api.endpoints.upload import router as upload_router
from app.database.connection import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="File Upload API",
    description="FastAPI with File Upload demo with SQLite",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(upload_router, prefix="/api/v1", tags=["file-upload"])

@app.get("/")
async def root():
    return {"message": "File Upload API", "status": "running", "docs":"/docs or /redoc"}