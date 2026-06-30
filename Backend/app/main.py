from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.routers import health
from app.routes import predict, recommend, feedback
from app.database.db import engine, Base, migrate_database
from app.services.emotion_service import emotion_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables and load ML models once
    migrate_database()
    Base.metadata.create_all(bind=engine)
    emotion_service.load_models()
    yield


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount endpoints
app.include_router(health.router, prefix=settings.api_v1_prefix)
app.include_router(predict.router)
app.include_router(recommend.router)
app.include_router(feedback.router)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Mood-Based Music Recommendation API"}

