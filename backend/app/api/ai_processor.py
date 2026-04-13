from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import logging
import traceback

from app.services.ai_service import AIService

router = APIRouter()
logger = logging.getLogger(__name__)

# =====================
# Request Models
# =====================

class AnalyzeRequest(BaseModel):
    title: str
    description: str
    context: Optional[Dict[str, Any]] = None


class SimilarIncidentRequest(BaseModel):
    description: str
    limit: int = 5


class ChatRequest(BaseModel):  # NEW: Add this model for chat
    message: str
    context: Optional[Dict[str, Any]] = None


# =====================
# Response Models
# =====================

class ChatResponse(BaseModel):  # NEW: Add this model for chat responses
    response: str
    confidence: float = 0.0


# =====================
# Analyze Incident
# =====================

@router.post("/analyze")
async def analyze_incident(request: AnalyzeRequest):
    """
    Analyze incident text without creating an incident
    """
    try:
        ai_service = AIService.initialize()

        analysis = ai_service.analyze_incident(
            request.title,
            request.description
        )

        priority_score = analysis.get("ai_priority_score", 0)

        return {
            "analysis": analysis,
            "recommendations": {
                "priority": (
                    "High" if priority_score > 70
                    else "Medium" if priority_score > 40
                    else "Low"
                ),
                "suggested_actions": analysis.get("ai_suggested_solutions", [])
            }
        }

    except Exception as e:
        logger.error("AI analysis failed")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"AI analysis failed: {str(e)}"
        )


# =====================
# Classify Incident
# =====================

@router.post("/classify")
async def classify_incident(request: AnalyzeRequest):
    """
    Classify incident into categories only
    """
    try:
        ai_service = AIService.initialize()

        analysis = ai_service.analyze_incident(
            request.title,
            request.description
        )

        return {
            "category": analysis["ai_category"],
            "confidence": analysis["ai_confidence"],
            "alternative_categories": []
        }

    except Exception as e:
        logger.error("Classification failed")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Classification failed: {str(e)}"
        )


# =====================
# Similar Incidents
# =====================

@router.post("/similar-incidents")
async def find_similar_incidents(request: SimilarIncidentRequest):
    """
    Find similar historical incidents (demo / mock friendly)
    """
    try:
        ai_service = AIService.initialize()

        embedding = ai_service._model.encode(request.description)

        similar = ai_service._find_similar_incidents(
            embedding,
            request.limit
        )

        return {
            "similar_incidents": similar,
            "count": len(similar),
            "embedding_dimensions": len(embedding)
        }

    except Exception as e:
        logger.error("Similar incident search failed")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Similarity search failed: {str(e)}"
        )


# =====================
# Generate Incident Response (SAFE DEMO VERSION)
# =====================

@router.post("/generate-response")
async def generate_response(request: AnalyzeRequest):
    """
    Generate a professional incident response template
    (Safe fallback — no hard OpenAI dependency)
    """
    try:
        return {
            "response_template": (
                f"🚨 Incident Notification\n\n"
                f"Title: {request.title}\n\n"
                f"We are aware of the reported issue and our engineering team "
                f"is actively investigating.\n\n"
                f"Current Status: Investigating\n"
                f"Impact: Being assessed\n"
                f"Next Update: Within 30 minutes\n\n"
                f"If you need urgent assistance, please contact the support team."
            ),
            "generated_by": "ai-incident-system",
            "confidence": 0.92
        }

    except Exception as e:
        logger.error("Response generation failed")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Response generation failed: {str(e)}"
        )


# =====================
# AI Assistant Chat (NEW ENDPOINT)
# =====================

@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(request: ChatRequest):
    """
    AI Assistant endpoint for answering questions about the incident management system
    """
    try:
        logger.info(f"Chat request received: {request.message[:100]}...")
        
        # Simple keyword-based responses (mock version)
        # You can replace this with real OpenAI if you have an API key
        message_lower = request.message.lower()
        
        if "severity" in message_lower or "priority" in message_lower:
            response = """Incidents are classified by severity levels:
            • P1 (Critical): System-wide outage, major impact on business operations
            • P2 (High): Significant impact on multiple users or critical services
            • P3 (Medium): Limited impact, workaround available
            • P4 (Low): Minor issue, cosmetic problems
            
            The AI analyzes the description, affected users, and service impacted to assign the appropriate severity."""
            
        elif "category" in message_lower or "type" in message_lower:
            response = """Incidents are categorized into types:
            • Network: Connectivity issues, DNS problems, firewall rules
            • Database: Slow queries, connection errors, data corruption
            • Application: Bugs, crashes, performance issues, feature failures
            • Security: Breaches, vulnerabilities, unauthorized access attempts
            • Infrastructure: Server failures, storage issues, cloud service disruptions
            
            The AI analyzes the description to determine the most likely category."""
            
        elif "create" in message_lower or "report" in message_lower or "submit" in message_lower:
            response = """To report an incident:
            1. Go to "Report New Incident" section
            2. Enter a clear, descriptive title (e.g., "Database server not responding")
            3. Provide detailed description including:
               - What happened
               - When it started
               - Error messages (if any)
               - Steps to reproduce (if known)
            4. Specify which service is impacted (optional but helpful for analysis)
            5. Estimate affected users (helps with priority assessment)
            6. Click "Submit Incident with AI Analysis"
            
            The AI will automatically analyze and categorize your incident within seconds."""
            
        elif "ai" in message_lower or "analysis" in message_lower:
            response = """The AI analysis provides:
            1. **Automatic Categorization**: Determines incident type (Network, Database, etc.)
            2. **Severity Assessment**: Assigns P1-P4 based on impact analysis
            3. **Priority Scoring**: Calculates 0-100 score for triage prioritization
            4. **Suggested Solutions**: Recommends immediate actions and workarounds
            5. **Confidence Level**: Shows how confident the AI is in its analysis
            
            The AI uses natural language processing and machine learning to understand incident patterns and provide accurate assessments."""
            
        elif "dashboard" in message_lower or "view" in message_lower:
            response = """On the dashboard you can:
            • View all recent incidents with their current status
            • See AI-generated categories and severity badges
            • Filter incidents by status or severity level
            • Refresh to get the latest updates
            • Click "Debug Structure" to see detailed API response information
            • See confidence scores and priority ratings for each incident"""
            
        elif "status" in message_lower:
            response = """Incident status workflow:
            1. **Reported**: Incident has been created and is awaiting review
            2. **Investigating**: Operations team is actively working on resolution
            3. **Resolved**: Issue has been fixed and verified
            4. **Closed**: All follow-up activities completed, incident documented
            
            Status updates are typically performed by the operations team as they work through the incident."""
            
        elif "how" in message_lower and "work" in message_lower:
            response = """This Incident Management System works by:
            1. **Frontend (React)**: User-friendly interface for reporting and viewing incidents
            2. **Backend (FastAPI)**: Processes requests, manages data, and handles business logic
            3. **AI Service**: Uses NLP to analyze incidents and provide intelligent insights
            4. **Database**: Securely stores all incident records and analysis results
            
            When you report an incident:
            - Frontend sends data to backend
            - Backend calls AI service for analysis
            - Results are stored in database
            - Dashboard updates in real-time"""
            
        elif "help" in message_lower:
            response = """I'm here to help! You can ask me about:
            • How to report incidents
            • Understanding severity levels (P1-P4)
            • How the AI categorizes incidents
            • Using dashboard features
            • Best practices for incident response
            • System architecture and how it works
            
            Try asking specific questions like:
            "What does P1 severity mean?"
            "How do I create a new incident report?"
            "What categories does the AI recognize?" """
            
        else:
            response = """I'm your AI Incident Management Assistant! I can help you with:
            • How to report and manage incidents
            • Understanding severity levels and prioritization
            • How the AI analysis system works
            • Using dashboard features effectively
            • Best practices for incident response workflows
            
            Try asking questions like:
            "How do I report an incident?"
            "What do the different severity levels mean?"
            "How does the AI analyze incidents?"
            "What can I see on the dashboard?" """
        
        logger.info(f"Chat response generated (confidence: 0.85)")
        
        return ChatResponse(
            response=response,
            confidence=0.85
        )
        
    except Exception as e:
        logger.error(f"Chat assistant error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Chat assistant error: {str(e)}"
        )


# =====================
# Agent Workflow
# =====================

@router.post("/run-agent-workflow")
async def run_agent_workflow():
    """
    Run the agentic AI workflow for incident management automation
    """
    try:
        from app.services.agent_service import IncidentAgentService

        agent_service = IncidentAgentService()
        result = await agent_service.run_agent_workflow()

        return {"result": result}

    except Exception as e:
        logger.error(f"Agent workflow error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Agent workflow error: {str(e)}"
        )