from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from backend.routers import defects
from backend.database import engine, Base
from backend.config import settings
from backend.services.detection import load_model
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Setup database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    # Load YOLO model
    app.state.yolo_model = None
    if os.path.exists(settings.MODEL_PATH):
        app.state.yolo_model = load_model(settings.MODEL_PATH)
    else: # Provide mock or log warning
        print(f"WARNING: Model file not found at {settings.MODEL_PATH}. Inference will return empty results.")
        
    yield
    
app = FastAPI(
    title="RoadGuard AI Backend",
    description="API for detecting and mapping road infrastructure health",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(defects.router)

@app.get("/")
async def root():
    return {"message": "Welcome to RoadGuard AI API. Visit /docs for documentation."}
