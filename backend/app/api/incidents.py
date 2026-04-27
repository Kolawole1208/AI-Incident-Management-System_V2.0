from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import random
import traceback
import time
from datetime import datetime
from ..models.database import SessionLocal
from ..models.incident import Incident, IncidentSeverity
from ..services.ai_service import AIService
from ..services.agent_service import IncidentAgentService
from ..monitoring import TelemetryService
import asyncio

router = APIRouter()

# Define the request models
class IncidentRequest(BaseModel):
    title: str
    description: str
    service_impacted: Optional[str] = None
    affected_users: Optional[int] = None  # Use None as a neutral default

class IncidentUpdateRequest(BaseModel):
    status: Optional[str] = None
    severity: Optional[str] = None
    fix_result: Optional[Dict[str, Any]] = None

@router.post("/")
async def create_incident(incident: IncidentRequest):
    try:
        start_time = time.time()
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
            incident_id = db_incident.id
            
            # Track incident analysis in telemetry
            duration_ms = (time.time() - start_time) * 1000
            severity_str = db_incident.severity.value
            TelemetryService.track_incident_analysis(
                incident_id=str(incident_id),
                severity=severity_str,
                duration_ms=duration_ms
            )
            
            incident_data = {
                "id": db_incident.id,
                "incident_id": db_incident.incident_id,
                "title": db_incident.title,
                "description": db_incident.description,
                "service_impacted": db_incident.service_impacted,
                "affected_users": db_incident.affected_users,
                "status": db_incident.status.value,
                "severity": db_incident.severity.value,
                "created_at": db_incident.created_at.isoformat() if db_incident.created_at else None
            }

            # ✨ NEW: Immediately trigger agent workflow for this incident
            agent_service = IncidentAgentService()
            agent_actions = await agent_service.analyze_and_trigger_for_incident(incident_id)

            return {
                "incident": incident_data,
                "ai_analysis": ai_result,
                "agent_actions": agent_actions,
                "message": "Incident created successfully with AI analysis and immediate agent processing"
            }
        finally:
            db.close()

    except Exception as e:
        # Log the error in console
        traceback.print_exc()
        TelemetryService.track_exception(e, {"endpoint": "create_incident"})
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

@router.get("/{incident_id}")
async def get_incident(incident_id: int):
    """Get a specific incident by ID"""
    try:
        db = SessionLocal()
        try:
            incident = db.query(Incident).filter(Incident.id == incident_id).first()
            
            if not incident:
                raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")
            
            return {
                "incident": {
                    "id": incident.id,
                    "incident_id": incident.incident_id,
                    "title": incident.title,
                    "description": incident.description,
                    "status": incident.status.value if incident.status else "unknown",
                    "severity": incident.severity.value if incident.severity else "unknown",
                    "service_impacted": incident.service_impacted,
                    "affected_users": incident.affected_users,
                    "ai_category": incident.ai_category,
                    "ai_confidence": incident.ai_confidence,
                    "ai_priority_score": incident.ai_priority_score,
                    "created_at": incident.created_at.isoformat() if incident.created_at else None
                }
            }
        finally:
            db.close()
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.patch("/{incident_id}")
async def update_incident(incident_id: int, update: IncidentUpdateRequest):
    """Update an incident's status and other fields"""
    try:
        db = SessionLocal()
        try:
            incident = db.query(Incident).filter(Incident.id == incident_id).first()
            
            if not incident:
                raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")
            
            # Update status if provided
            if update.status:
                status_map = {
                    'reported': 'reported',
                    'acknowledged': 'acknowledged',
                    'in_progress': 'in_progress',
                    'resolved': 'resolved',
                    'escalated': 'escalated'
                }
                if update.status.lower() in status_map:
                    # Update status field (assuming it's a string or enum)
                    incident.status = update.status.lower()
            
            # Update severity if provided
            if update.severity:
                severity_map = {
                    'p1': IncidentSeverity.P1,
                    'p2': IncidentSeverity.P2,
                    'p3': IncidentSeverity.P3,
                    'p4': IncidentSeverity.P4,
                }
                if update.severity.lower() in severity_map:
                    incident.severity = severity_map[update.severity.lower()]
            
            # Store fix result if provided
            if update.fix_result:
                # Store as JSON string in a custom field (you might add this to the model)
                incident.ai_analysis = str(update.fix_result)
            
            db.commit()
            db.refresh(incident)
            
            return {
                "incident": {
                    "id": incident.id,
                    "incident_id": incident.incident_id,
                    "title": incident.title,
                    "status": incident.status,
                    "severity": incident.severity.value if incident.severity else "unknown",
                    "updated_at": datetime.now().isoformat()
                },
                "message": "Incident updated successfully"
            }
        finally:
            db.close()
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
