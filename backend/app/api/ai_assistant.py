from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.openai_service import OpenAIService
from app.services.system_knowledge import SYSTEM_KNOWLEDGE
from datetime import datetime
import logging

router = APIRouter(prefix="/api/v1/assistant", tags=["assistant"])
logger = logging.getLogger(__name__)

class AssistantRequest(BaseModel):
    question: str
    context: dict = None  # Can include current incident data, user info, etc.

class AssistantResponse(BaseModel):
    answer: str
    sources: list = []
    timestamp: datetime

@router.post("/chat")
async def chat_with_assistant(request: AssistantRequest):
    """
    Chat endpoint for AI Assistant
    """
    try:
        # Get system context
        system_context = SYSTEM_KNOWLEDGE
        
        # Add live data if available
        live_context = ""
        if request.context:
            if "current_incidents_count" in request.context:
                live_context += f"\nCurrent Incidents: {request.context['current_incidents_count']} incidents in system."
            if "recent_activity" in request.context:
                live_context += f"\nRecent Activity: {request.context['recent_activity']}"
        
        # Combine all context
        full_context = f"{system_context}\n{live_context}\n\nUser Question: {request.question}"
        
        # Get AI response
        ai_service = OpenAIService()
        response = await ai_service.chat_completion(
            system_prompt="You are a helpful AI Assistant for an Incident Management System. Answer questions based on the provided system knowledge.",
            user_message=full_context,
            temperature=0.3  # Lower temperature for factual responses
        )
        
        return AssistantResponse(
            answer=response,
            sources=["system_knowledge", "incident_database"],
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Assistant chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/explain")
async def explain_concept(concept: str):
    """
    Explain specific concepts about the system
    """
    explanations = {
        "severity": "**Severity Levels** explain impact:\n- P1: Service down, major business impact\n- P2: Major functionality impaired\n- P3: Minor issues, workaround exists\n- P4: Cosmetic issues, no workflow impact",
        "ai_analysis": "**AI Analysis Process**:\n1. Natural Language Understanding\n2. Pattern matching with historical incidents\n3. Context-aware classification\n4. Confidence scoring\n5. Solution suggestion",
        "workflow": "**Incident Workflow**:\n1. Reported → 2. Triaged → 3. Investigating → 4. Resolved → 5. Closed",
        "priority_score": "**Priority Score (0-100)**:\n- 90-100: Critical - Immediate action\n- 70-89: High - Address within hours\n- 50-69: Medium - Address within 24h\n- 0-49: Low - Schedule for later",
    }
    
    return {
        "concept": concept,
        "explanation": explanations.get(concept.lower(), f"I can explain: {', '.join(explanations.keys())}")
    }