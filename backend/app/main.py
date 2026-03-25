from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from datetime import datetime

from app.api import incidents, ai_processor
from app.models.database import engine, Base
from app.services.ai_service import AIService

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Lifespan manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up Incident AI System...")

    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    # Initialize AIService singleton
    # Make sure your AIService class has the initialize() classmethod
    # Initialize AIService singleton
    # validation happens inside the service using os.getenv("OPENAI_API_KEY")
    ai_service_instance = AIService.initialize()
    logger.info(f"AIService instance created: {ai_service_instance}")

    yield

    logger.info("Shutting down Incident AI System...")

# Create FastAPI app
app = FastAPI(
    title="AI Incident Management System",
    description="AI-powered incident classification, prioritization and resolution",
    version="2.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(incidents.router, prefix="/api/v1/incidents", tags=["incidents"])
app.include_router(ai_processor.router, prefix="/api/v1/ai", tags=["ai"])

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "AI Incident Management System",
        "version": app.version,
        "status": "operational"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }
