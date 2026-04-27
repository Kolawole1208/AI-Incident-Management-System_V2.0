from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import logging
import os
import time
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Use relative imports for proper module resolution
from .api import incidents, ai_processor
from .models.database import engine, Base
from .services.ai_service import AIService
from .services.agent_service import IncidentAgentService
from .monitoring import TelemetryService

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def agent_workflow_scheduler() -> None:
    interval = int(os.getenv("AGENT_WORKFLOW_INTERVAL_SECONDS", "900"))
    agent_service = IncidentAgentService()

    while True:
        logger.info("Starting scheduled agent workflow run...")
        start_time = time.time()
        try:
            result = await agent_service.run_agent_workflow()
            duration_ms = (time.time() - start_time) * 1000
            incident_count = result.get("incidents_processed", 0) if isinstance(result, dict) else 0
            
            logger.info(f"Scheduled agent workflow completed: {result}")
            
            # Track the workflow execution
            TelemetryService.track_ai_agent_execution(
                incident_count=incident_count,
                duration_ms=duration_ms
            )
        except Exception as exc:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(f"Scheduled agent workflow failure: {exc}", exc_info=True)
            TelemetryService.track_ai_agent_execution(
                incident_count=0,
                duration_ms=duration_ms,
                error=str(exc)
            )

        await asyncio.sleep(interval)


# Lifespan manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up Incident AI System...")

    # Initialize telemetry (Application Insights)
    logger.info("Initializing Application Insights telemetry...")
    TelemetryService.initialize()

    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    # Initialize AIService singleton
    # Make sure your AIService class has the initialize() classmethod
    # Initialize AIService singleton
    # validation happens inside the service using os.getenv("OPENAI_API_KEY")
    ai_service_instance = AIService.initialize()
    logger.info(f"AIService instance created: {ai_service_instance}")

    # Start periodic agent workflow task
    app.state.agent_workflow_task = asyncio.create_task(agent_workflow_scheduler())

    yield

    logger.info("Shutting down Incident AI System...")
    app.state.agent_workflow_task.cancel()
    try:
        await app.state.agent_workflow_task
    except asyncio.CancelledError:
        logger.info("Agent workflow scheduler task cancelled")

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
