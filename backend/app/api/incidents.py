from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import random
import traceback

router = APIRouter()

# Define the request model
class IncidentRequest(BaseModel):
    title: str
    description: str
    service_impacted: Optional[str] = None
    affected_users: Optional[int] = None  # Use None as a neutral default

class MockAIService:
    @classmethod
    def initialize(cls):
        return cls()

    def analyze_incident(self, title: str, description: str) -> dict:
        """Mock AI analysis"""
        categories = ["network", "application", "database", "security", "infrastructure"]
        category = random.choice(categories)

        return {
            "ai_category": category,
            "ai_confidence": round(random.uniform(0.70, 0.95), 2),
            "ai_priority_score": random.randint(30, 95),
            "ai_summary": f"Analysis of: {title}",
            "ai_tags": ["urgent" if "urgent" in description.lower() else "normal", category],
            "ai_severity": random.choice(["P1", "P2", "P3", "P4"]),
            "ai_suggested_solutions": [
                "Check system logs",
                "Restart affected services",
                "Verify network connectivity"
            ]
        }

@router.post("/")
async def create_incident(incident: IncidentRequest):
    try:
        # Use mock AI service
        ai_service = MockAIService.initialize()

        # Analyze the incident
        ai_result = ai_service.analyze_incident(
            incident.title,
            incident.description
        )

        return {
            "incident": {
                "title": incident.title,
                "description": incident.description,
                "service_impacted": incident.service_impacted,
                "affected_users": incident.affected_users
            },
            "ai_analysis": ai_result,
            "message": "Incident created successfully with mock AI analysis"
        }
    except Exception as e:
        # Log the error in console
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
async def list_incidents():
    """List mock incidents"""
    return {
        "incidents": [
            {
                "id": "INC-20240101-ABC123",
                "title": "API Gateway Timeout",
                "description": "Users experiencing 504 errors",
                "status": "open",
                "priority": "High"
            }
        ],
        "count": 1
    }
