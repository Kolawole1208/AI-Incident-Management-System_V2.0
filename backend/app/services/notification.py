import logging
from typing import List
from app.models.incident import Incident

logger = logging.getLogger(__name__)

class NotificationService:
    
    @staticmethod
    def notify_new_incident(incident: Incident):
        """Notify about new incident"""
        message = f"🚨 New Incident: {incident.incident_id}\n" \
                 f"Title: {incident.title}\n" \
                 f"Severity: {incident.severity.value}\n" \
                 f"Category: {incident.ai_category}\n" \
                 f"Priority Score: {incident.ai_priority_score}/100"
        
        logger.info(f"Notification: {message}")
        
        # In production, this would send to:
        # - Slack/Teams
        # - Email
        # - PagerDuty/Opsgenie
        # - SMS
        
        print(f"[NOTIFICATION] {message}")
    
    @staticmethod
    def notify_status_change(incident: Incident):
        """Notify about status change"""
        message = f"📊 Incident Update: {incident.incident_id}\n" \
                 f"Status changed to: {incident.status.value}\n" \
                 f"Assigned to: {incident.assigned_to or 'Unassigned'}"
        
        logger.info(f"Status Change: {message}")
        print(f"[STATUS UPDATE] {message}")
    
    @staticmethod
    def escalate_incident(incident: Incident):
        """Escalate high priority incidents"""
        if incident.severity.value in ["P1", "P2"]:
            escalation_msg = f"🆘 ESCALATION REQUIRED\n" \
                           f"Incident: {incident.incident_id}\n" \
                           f"Severity: {incident.severity.value}\n" \
                           f"Title: {incident.title}\n" \
                           f"AI Priority Score: {incident.ai_priority_score}/100"
            
            logger.warning(f"Escalation: {escalation_msg}")
            print(f"[ESCALATION] {escalation_msg}")