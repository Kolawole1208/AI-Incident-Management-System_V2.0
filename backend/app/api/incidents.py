from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import random
import traceback
from app.models.database import SessionLocal
from app.models.incident import Incident, IncidentSeverity
from app.services.ai_service import AIService

router = APIRouter()

# Define the request model
class IncidentRequest(BaseModel):
    title: str
    description: str
    service_impacted: Optional[str] = None
    affected_users: Optional[int] = None  # Use None as a neutral default

@router.post("/")
async def create_incident(incident: IncidentRequest):
    try:
        # Use real AI service for analysis
        ai_service = AIService.initialize()

        # Analyze the incident
        ai_result = ai_service.analyze_incident(
            incident.title,
            incident.description
        )

        # Create incident in database
        db = SessionLocal()
        try:
            # Map AI result to database fields
            severity_map = {
                'P1': IncidentSeverity.P1,
                'P2': IncidentSeverity.P2,
                'P3': IncidentSeverity.P3,
                'P4': IncidentSeverity.P4,
                'Critical': IncidentSeverity.P1,
                'High': IncidentSeverity.P2,
                'Medium': IncidentSeverity.P3,
                'Low': IncidentSeverity.P4
            }

            db_incident = Incident(
                title=incident.title,
                description=incident.description,
                service_impacted=incident.service_impacted or '',
                affected_users=incident.affected_users or 0,
                ai_category=ai_result.get('ai_category', 'Uncategorized'),
                ai_confidence=ai_result.get('ai_confidence', 0.85),
                ai_priority_score=ai_result.get('ai_priority_score', 50.0),
                ai_tags=ai_result.get('ai_tags', []),
                ai_suggested_solutions=ai_result.get('ai_suggested_solutions', []),
                severity=severity_map.get(ai_result.get('ai_severity', 'P3'), IncidentSeverity.P3),
                ai_analysis=str(ai_result)  # Store full AI analysis as JSON string
            )

            db.add(db_incident)
            db.commit()
            db.refresh(db_incident)

            return {
                "incident": {
                    "id": db_incident.id,
                    "incident_id": db_incident.incident_id,
                    "title": db_incident.title,
                    "description": db_incident.description,
                    "service_impacted": db_incident.service_impacted,
                    "affected_users": db_incident.affected_users,
                    "status": db_incident.status.value,
                    "severity": db_incident.severity.value,
                    "created_at": db_incident.created_at.isoformat() if db_incident.created_at else None
                },
                "ai_analysis": ai_result,
                "message": "Incident created successfully with AI analysis"
            }
        finally:
            db.close()

    except Exception as e:
        # Log the error in console
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
async def list_incidents():
    """List incidents from database"""
    try:
        db = SessionLocal()
        try:
            incidents = db.query(Incident).order_by(Incident.created_at.desc()).all()

            incident_list = []
            for inc in incidents:
                incident_list.append({
                    "id": inc.id,
                    "incident_id": inc.incident_id,
                    "title": inc.title,
                    "description": inc.description,
                    "status": inc.status.value if inc.status else "unknown",
                    "severity": inc.severity.value if inc.severity else "unknown",
                    "service_impacted": inc.service_impacted,
                    "affected_users": inc.affected_users,
                    "ai_category": inc.ai_category,
                    "ai_confidence": inc.ai_confidence,
                    "ai_priority_score": inc.ai_priority_score,
                    "created_at": inc.created_at.isoformat() if inc.created_at else None
                })

            return {
                "incidents": incident_list,
                "count": len(incident_list)
            }
        finally:
            db.close()
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
