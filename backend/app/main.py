from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.admin import router as admin_router
from app.api.analysis import router as analysis_router
from app.api.analytics import router as analytics_router
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.comparison import router as comparison_router
from app.api.examinations import router as examinations_router
from app.api.patients import router as patients_router
from app.api.reports import router as reports_router
from app.api.triage import router as triage_router
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
import app.models.models  # Ensure models are registered on Base.metadata
from app.database.seed import seed_database

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("medvision")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing MedVision AI database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Seeding default roles, demonstration users, triage rules, and synthetic patients...")
    db = SessionLocal()
    try:
        seed_database(db)
        logger.info("Database seeding completed.")
    finally:
        db.close()
    yield
    logger.info("Shutting down MedVision AI backend.")


app = FastAPI(
    title="MedVision AI Backend API",
    description="Intelligent Chest X-Ray Analysis and Clinical Reporting System REST API",
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
api_v1 = settings.API_V1_STR
app.include_router(auth_router, prefix=api_v1)
app.include_router(patients_router, prefix=api_v1)
app.include_router(examinations_router, prefix=api_v1)
app.include_router(analysis_router, prefix=api_v1)
app.include_router(reports_router, prefix=api_v1)
app.include_router(triage_router, prefix=api_v1)
app.include_router(chat_router, prefix=api_v1)
app.include_router(comparison_router, prefix=api_v1)
app.include_router(analytics_router, prefix=api_v1)
app.include_router(admin_router, prefix=api_v1)


@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "model": settings.AI_MODEL_WEIGHTS,
        "device": settings.DEVICE,
    }


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to MedVision AI: Intelligent Chest X-Ray Analysis & Clinical Reporting System",
        "docs": "/docs",
        "health": "/health",
        "api_v1": settings.API_V1_STR,
    }
