import os
import logging
import httpx
import json
import re
from typing import List, Dict, Any, Annotated
from datetime import datetime
import openai
from dotenv import load_dotenv
from .ai_service import AIService
from ..models.database import SessionLocal
from ..models.incident import Incident
from ..monitoring import TelemetryService

load_dotenv()

logger = logging.getLogger(__name__)

# Initialize Azure OpenAI client
azure_openai_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
azure_openai_key = os.getenv("AZURE_OPENAI_KEY")
azure_openai_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

if azure_openai_endpoint and azure_openai_key and azure_openai_deployment:
    openai_client = openai.AzureOpenAI(
        azure_endpoint=azure_openai_endpoint,
        api_key=azure_openai_key,
        api_version="2024-02-15-preview"
    )
else:
    openai_client = None
    logger.warning("Azure OpenAI not configured. Set AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, and AZURE_OPENAI_DEPLOYMENT")

class IncidentAgentService:
    def __init__(self):
        self.ai_service = AIService.initialize()
        # Logic App webhook URL can be provided via environment for flexibility and security.
        # Falls back to previous hardcoded value for compatibility.
        # Support both env names for backward compatibility
        self.logic_app_url = os.getenv("LOGIC_APP_WEBHOOK_URL") or os.getenv("LOGIC_APP_TRIGGER_URL") or (
            "https://prod-00.northcentralus.logic.azure.com:443/workflows/45b2af86b4604795bb48da3b53733fe7/triggers/When_an_HTTP_request_is_received/paths/invoke?api-version=2016-10-01&sp=%2Ftriggers%2FWhen_an_HTTP_request_is_received%2Frun&sv=1.0&sig=RHGmCA9OXRe66DdJ_RckZgky6ItsLMwferws82tGXZ0"
        )
        self.fabric_pipeline_url = os.getenv("FABRIC_PIPELINE_TRIGGER_URL")
        
        # Log webhook configuration status
        self._log_webhook_status()

    async def get_recent_incidents(self, limit: Annotated[int, "Number of recent incidents to retrieve"] = 10) -> str:
        """Get recent incidents from the database"""
        try:
            db = SessionLocal()
            incidents = db.query(Incident).order_by(Incident.created_at.desc()).limit(limit).all()
            db.close()

            incident_list = []
            for inc in incidents:
                incident_list.append({
                    "id": inc.id,
                    "title": inc.title,
                    "description": inc.description,
                    "category": inc.category,
                    "priority": inc.priority,
                    "severity": inc.severity,
                    "status": inc.status,
                    "created_at": str(inc.created_at)
                })

            return f"Recent {len(incident_list)} incidents: {incident_list}"
        except Exception as e:
            logger.error(f"Error getting incidents: {e}")
            return f"Error retrieving incidents: {str(e)}"

    async def analyze_incident(self, incident_id: Annotated[int, "ID of the incident to analyze"]) -> str:
        """Analyze a specific incident using AI"""
        try:
            db = SessionLocal()
            incident = db.query(Incident).filter(Incident.id == incident_id).first()
            db.close()

            if not incident:
                return f"Incident {incident_id} not found"

            analysis = self.ai_service.analyze_incident(incident.title, incident.description)
            return f"Analysis for incident {incident_id}: {analysis}"
        except Exception as e:
            logger.error(f"Error analyzing incident: {e}")
            return f"Error analyzing incident: {str(e)}"

    async def analyze_incident_with_azure_ai(self, incident_title: str, incident_description: str) -> Dict[str, Any]:
        """Analyze incident using Azure OpenAI and return action decision"""
        if not openai_client:
            logger.warning("Azure OpenAI client not initialized")
            return {"action": "escalate", "reason": "Azure OpenAI not configured"}

        try:
            system_prompt = """You are an incident management assistant. Analyze the provided incident and decide the appropriate action.

Respond with a JSON object only, with no markdown, no code fences, and no extra text.
The JSON must contain:
- action: one of "alert", "fix", or "escalate"
- reason: brief explanation for the decision
- severity: P1, P2, P3, or P4

Make decisions based on:
- Keywords in description (critical, urgent, down, outage = higher severity)
- Service impact (database, auth, payment = higher severity)
- Affected users count
- Known patterns"""

            response = openai_client.chat.completions.create(
                model=azure_openai_deployment,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Title: {incident_title}\n\nDescription: {incident_description}"}
                ],
                temperature=0.2,
                max_tokens=500
            )

            content = response.choices[0].message.content
            cleaned = content.strip()

            # Remove Markdown code fences if the model returned a JSON block
            if cleaned.startswith("```"):
                cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
                cleaned = re.sub(r"```$", "", cleaned, flags=re.IGNORECASE).strip()

            # Parse JSON response
            try:
                decision = json.loads(cleaned)
                return decision
            except json.JSONDecodeError:
                # Try to extract JSON object from text if code fences or extra text are present
                match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
                if match:
                    try:
                        decision = json.loads(match.group(0))
                        return decision
                    except json.JSONDecodeError:
                        pass

                logger.warning(f"Failed to parse Azure OpenAI response as JSON: {content}")
                return {"action": "escalate", "reason": cleaned, "severity": "P2"}

        except Exception as e:
            # Log and track exceptions with telemetry. Detect common auth errors to give actionable guidance.
            err_text = str(e)
            logger.error(f"Error calling Azure OpenAI: {err_text}")

            # Track exception in Application Insights if telemetry initialized
            try:
                TelemetryService.track_exception(e, {"service": "azure_openai", "deployment": azure_openai_deployment})
            except Exception:
                logger.debug("TelemetryService.track_exception failed or telemetry not initialized")

            # Provide clearer guidance for authentication/endpoint errors
            lowered = err_text.lower()
            if "401" in lowered or "access denied" in lowered or "invalid subscription key" in lowered or "invalid api key" in lowered:
                logger.error("Azure OpenAI authentication failed. Verify AZURE_OPENAI_KEY, AZURE_OPENAI_ENDPOINT and that the key is for this resource/region.")
                return {"action": "escalate", "reason": "Azure OpenAI authentication failed (401). Check key/endpoint.", "severity": "P2"}

            return {"action": "escalate", "reason": err_text, "severity": "P2"}

    def _log_webhook_status(self) -> None:
        """Log webhook configuration status for debugging"""
        if self.logic_app_url:
            logger.info("✓ Logic Apps webhook URL configured: %s", self.logic_app_url)
            if "logic.azure.com" in self.logic_app_url and "sig=" not in self.logic_app_url:
                logger.warning("Logic App webhook URL looks like it may be missing the trigger signature (sig=). Verify the Workflow trigger URL in the Azure Portal.")
        else:
            logger.warning("⚠️ Logic Apps webhook URL not configured (alerts will be mocked)")
        
        if self.fabric_pipeline_url:
            logger.info("✓ Fabric pipeline webhook URL configured")
        else:
            logger.warning("⚠️ Fabric pipeline webhook URL not configured (fixes will be mocked)")

    async def trigger_alert(self, message: Annotated[str, "Alert message to send"]) -> str:
        """Trigger an alert via Logic Apps (or mock if URL not configured)"""
        try:
            if not self.logic_app_url:
                # Mock implementation - just log and return success
                logger.info(f"[MOCK - Logic Apps not configured] Alert would be sent: {message}")
                return f"[MOCK] Alert triggered: {message}"

            payload = {"message": message, "type": "alert"}
            logger.info(f"Triggering Logic Apps alert webhook for: {message[:50]}...")
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(self.logic_app_url, json=payload)

            if response.status_code in [200, 202]:
                logger.info(f"✓ Alert webhook succeeded (status {response.status_code})")
                return f"Alert triggered successfully: {message}"
            else:
                logger.error(f"✗ Alert webhook failed: {response.status_code} - {response.text[:200]}")
                return f"Failed to trigger alert: {response.status_code} - {response.text[:200]}"
        except Exception as e:
            logger.error(f"✗ Error triggering alert: {type(e).__name__} - {str(e)}")
            return f"Error triggering alert: {str(e)}"

    async def trigger_fix(self, incident_id: Annotated[int, "ID of the incident to fix"], fix_description: Annotated[str, "Description of the fix to apply"]) -> str:
        """Trigger an automated fix via Fabric pipeline (or mock if URL not configured)"""
        try:
            if not self.fabric_pipeline_url:
                # Mock implementation - just log and return success
                logger.info(f"[MOCK - Fabric pipeline not configured] Fix would be triggered for incident {incident_id}: {fix_description}")
                return f"[MOCK] Fix triggered for incident {incident_id}: {fix_description}"

            payload = {
                "incident_id": incident_id,
                "fix_description": fix_description,
                "type": "fix",
                "timestamp": str(datetime.now())
            }
            logger.info(f"Triggering Fabric pipeline fix webhook for incident {incident_id}")
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(self.fabric_pipeline_url, json=payload)

            if response.status_code in [200, 202, 204]:
                logger.info(f"✓ Fix webhook succeeded (status {response.status_code})")
                return f"Fix triggered for incident {incident_id}: {fix_description}"
            else:
                logger.error(f"✗ Fix webhook failed: {response.status_code} - {response.text[:200]}")
                return f"Failed to trigger fix: {response.status_code} - {response.text[:200]}"
        except Exception as e:
            logger.error(f"✗ Error triggering fix: {type(e).__name__} - {str(e)}")
            return f"Error triggering fix: {str(e)}"

    async def send_email_notification(self, subject: str, body: str, recipient_email: str = None) -> str:
        """Send email notification via SendGrid"""
        try:
            sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
            if not sendgrid_api_key or sendgrid_api_key == "SG.YOUR_SENDGRID_API_KEY":
                logger.info(f"[MOCK - SendGrid not configured] Email would be sent - Subject: {subject}")
                return "[MOCK] Email notification sent"

            from_email = os.getenv("NOTIFICATION_EMAIL_FROM", "noreply@incidentmanagement.com")
            to_email = recipient_email or os.getenv("NOTIFICATION_EMAIL_TO", "incidents@your-company.com")

            # Prepare email payload for SendGrid
            payload = {
                "personalizations": [
                    {
                        "to": [{"email": to_email}],
                        "subject": subject
                    }
                ],
                "from": {"email": from_email},
                "content": [
                    {
                        "type": "text/html",
                        "value": body
                    }
                ]
            }

            headers = {
                "Authorization": f"Bearer {sendgrid_api_key}",
                "Content-Type": "application/json"
            }

            logger.info(f"Sending email notification to {to_email}: {subject[:50]}...")
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    "https://api.sendgrid.com/v3/mail/send",
                    json=payload,
                    headers=headers
                )

            if response.status_code in [200, 202]:
                logger.info(f"✓ Email sent successfully (status {response.status_code})")
                return f"Email notification sent to {to_email}"
            else:
                logger.error(f"✗ Failed to send email: {response.status_code} - {response.text[:200]}")
                return f"Failed to send email: {response.status_code}"
        except Exception as e:
            logger.error(f"✗ Error sending email: {type(e).__name__} - {str(e)}")
            return f"Error sending email: {str(e)}"

    async def send_slack_notification(self, message: str, incident_title: str = "", severity: str = "INFO") -> str:
        """Send notification to Slack"""
        try:
            slack_webhook_url = os.getenv("SLACK_WEBHOOK_URL")
            if not slack_webhook_url or "YOUR" in slack_webhook_url:
                logger.info(f"[MOCK - Slack not configured] Slack message would be sent: {message[:50]}...")
                return "[MOCK] Slack notification sent"

            # Determine color based on severity
            color_map = {
                "P1": "#FF0000",  # Red
                "P2": "#FF9900",  # Orange
                "P3": "#FFFF00",  # Yellow
                "P4": "#00FF00"   # Green
            }
            color = color_map.get(severity, "#0099FF")  # Blue as default

            # Create Slack message with formatting
            slack_payload = {
                "username": os.getenv("SLACK_BOT_NAME", "Incident Manager Bot"),
                "channel": os.getenv("SLACK_CHANNEL", "#incidents"),
                "attachments": [
                    {
                        "color": color,
                        "title": f"🚨 {incident_title}" if incident_title else "Incident Alert",
                        "text": message,
                        "footer": "Incident Management System",
                        "ts": int(datetime.now().timestamp())
                    }
                ]
            }

            logger.info(f"Sending Slack notification: {message[:50]}...")
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(slack_webhook_url, json=slack_payload)

            if response.status_code in [200, 201]:
                logger.info(f"✓ Slack message sent successfully (status {response.status_code})")
                return "Slack notification sent"
            else:
                logger.error(f"✗ Failed to send Slack message: {response.status_code} - {response.text[:200]}")
                return f"Failed to send Slack message: {response.status_code}"
        except Exception as e:
            logger.error(f"✗ Error sending Slack notification: {type(e).__name__} - {str(e)}")
            return f"Error sending Slack notification: {str(e)}"

    async def analyze_and_trigger_for_incident(self, incident_id: int) -> Dict[str, Any]:
        """
        NEW: Immediately analyze a single incident and trigger appropriate actions
        Called when an incident is created to provide real-time responses
        """
        try:
            logger.info(f"⚡ IMMEDIATE: Analyzing incident {incident_id} for real-time triggering...")

            # Get the incident from database
            db = SessionLocal()
            incident = db.query(Incident).filter(Incident.id == incident_id).first()
            db.close()

            if not incident:
                logger.error(f"Incident {incident_id} not found")
                return {"action": "none", "reason": "Incident not found"}

            # Analyze incident with Azure OpenAI
            decision = await self.analyze_incident_with_azure_ai(incident.title, incident.description)
            action = decision.get("action", "escalate")
            reason = decision.get("reason", "")
            severity = decision.get("severity", "P3")

            logger.info(f"⚡ IMMEDIATE Decision for incident {incident.id}: {action} (severity: {severity})")

            agent_action = {
                "incident_id": incident.id,
                "incident_title": incident.title,
                "action": action,
                "reason": reason,
                "severity": severity,
                "notifications_sent": []
            }

            # Execute action based on AI decision
            if action == "alert":
                alert_message = f"🚨 IMMEDIATE ALERT: Incident {incident.id} ({severity}) - {incident.title}. Reason: {reason}"
                await self.trigger_alert(alert_message)
                await self.send_email_notification(
                    subject=f"[{severity}] Alert: {incident.title}",
                    body=f"<h2>Incident Alert</h2><p><strong>Title:</strong> {incident.title}</p><p><strong>Description:</strong> {incident.description}</p><p><strong>Severity:</strong> {severity}</p><p><strong>Reason:</strong> {reason}</p>"
                )
                await self.send_slack_notification(
                    message=f"Alert for incident {incident.id}: {incident.title}\n{reason}",
                    severity=severity,
                    incident_title=incident.title
                )
                agent_action["notifications_sent"] = ["logic_app", "email", "slack"]
                logger.info(f"✓ Alert triggered immediately for incident {incident.id}")

            elif action == "fix":
                fix_description = f"Automated fix for incident {incident.id}: {incident.title} - {reason}"
                await self.trigger_fix(incident.id, fix_description)
                agent_action["notifications_sent"] = ["fabric_pipeline"]
                logger.info(f"✓ Fix triggered immediately for incident {incident.id}")

            elif action == "escalate":
                logger.info(f"⚡ IMMEDIATE Escalation for incident {incident.id}: {reason}")
                escalation_message = f"🔴 IMMEDIATE ESCALATION: Incident {incident.id} ({severity}) - {incident.title}. Reason: {reason}"
                await self.trigger_alert(escalation_message)
                await self.send_email_notification(
                    subject=f"[ESCALATE] {severity}: {incident.title}",
                    body=f"<h2>Incident Escalation</h2><p><strong>Title:</strong> {incident.title}</p><p><strong>Description:</strong> {incident.description}</p><p><strong>Severity:</strong> {severity}</p><p><strong>Affected Users:</strong> {incident.affected_users}</p><p><strong>Reason for Escalation:</strong> {reason}</p>"
                )
                await self.send_slack_notification(
                    message=f"🔴 ESCALATION: Incident {incident.id} ({severity}) - {incident.title}\nReason: {reason}",
                    severity=severity,
                    incident_title=incident.title
                )
                agent_action["notifications_sent"] = ["logic_app", "email", "slack"]
                logger.info(f"✓ Escalation triggered immediately for incident {incident.id}")

            return agent_action

        except Exception as e:
            logger.error(f"✗ Error in immediate incident triggering: {type(e).__name__} - {str(e)}")
            return {
                "action": "error",
                "reason": str(e),
                "incident_id": incident_id
            }

    async def analyze_and_trigger_for_incident(self, incident_id: int) -> Dict[str, Any]:
        """
        NEW: Immediately analyze a single incident and trigger appropriate actions
        Called when an incident is created to provide real-time responses
        """
        try:
            logger.info(f"⚡ IMMEDIATE: Analyzing incident {incident_id} for real-time triggering...")

            # Get the incident from database
            db = SessionLocal()
            incident = db.query(Incident).filter(Incident.id == incident_id).first()
            db.close()

            if not incident:
                logger.error(f"Incident {incident_id} not found")
                return {"action": "none", "reason": "Incident not found"}

            # Analyze incident with Azure OpenAI
            decision = await self.analyze_incident_with_azure_ai(incident.title, incident.description)
            action = decision.get("action", "escalate")
            reason = decision.get("reason", "")
            severity = decision.get("severity", "P3")

            logger.info(f"⚡ IMMEDIATE Decision for incident {incident.id}: {action} (severity: {severity})")

            agent_action = {
                "incident_id": incident.id,
                "incident_title": incident.title,
                "action": action,
                "reason": reason,
                "severity": severity,
                "notifications_sent": []
            }

            # Execute action based on AI decision
            if action == "alert":
                alert_message = f"🚨 IMMEDIATE ALERT: Incident {incident.id} ({severity}) - {incident.title}. Reason: {reason}"
                await self.trigger_alert(alert_message)
                await self.send_email_notification(
                    subject=f"[{severity}] Alert: {incident.title}",
                    body=f"<h2>Incident Alert</h2><p><strong>Title:</strong> {incident.title}</p><p><strong>Description:</strong> {incident.description}</p><p><strong>Severity:</strong> {severity}</p><p><strong>Reason:</strong> {reason}</p>"
                )
                await self.send_slack_notification(
                    message=f"Alert for incident {incident.id}: {incident.title}\n{reason}",
                    severity=severity,
                    incident_title=incident.title
                )
                agent_action["notifications_sent"] = ["logic_app", "email", "slack"]
                logger.info(f"✓ Alert triggered immediately for incident {incident.id}")

            elif action == "fix":
                fix_description = f"Automated fix for incident {incident.id}: {incident.title} - {reason}"
                await self.trigger_fix(incident.id, fix_description)
                agent_action["notifications_sent"] = ["fabric_pipeline"]
                logger.info(f"✓ Fix triggered immediately for incident {incident.id}")

            elif action == "escalate":
                logger.info(f"⚡ IMMEDIATE Escalation for incident {incident.id}: {reason}")
                escalation_message = f"🔴 IMMEDIATE ESCALATION: Incident {incident.id} ({severity}) - {incident.title}. Reason: {reason}"
                await self.trigger_alert(escalation_message)
                await self.send_email_notification(
                    subject=f"[ESCALATE] {severity}: {incident.title}",
                    body=f"<h2>Incident Escalation</h2><p><strong>Title:</strong> {incident.title}</p><p><strong>Description:</strong> {incident.description}</p><p><strong>Severity:</strong> {severity}</p><p><strong>Affected Users:</strong> {incident.affected_users}</p><p><strong>Reason for Escalation:</strong> {reason}</p>"
                )
                await self.send_slack_notification(
                    message=f"🔴 ESCALATION: Incident {incident.id} ({severity}) - {incident.title}\nReason: {reason}",
                    severity=severity,
                    incident_title=incident.title
                )
                agent_action["notifications_sent"] = ["logic_app", "email", "slack"]
                logger.info(f"✓ Escalation triggered immediately for incident {incident.id}")

            return agent_action

        except Exception as e:
            logger.error(f"✗ Error in immediate incident triggering: {type(e).__name__} - {str(e)}")
            return {
                "action": "error",
                "reason": str(e),
                "incident_id": incident_id
            }

    async def run_agent_workflow(self) -> str:
        """Run the agentic workflow: monitor, analyze, decide actions"""
        if not openai_client:
            return "Azure OpenAI not configured. Set AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, and AZURE_OPENAI_DEPLOYMENT"

        try:
            logger.info("Starting incident agent workflow...")

            # Get recent incidents
            db = SessionLocal()
            recent_incidents = db.query(Incident).order_by(Incident.created_at.desc()).limit(10).all()
            db.close()

            if not recent_incidents:
                logger.info("No recent incidents found")
                return "No recent incidents to process"

            actions_taken = []

            for incident in recent_incidents:
                logger.info(f"Processing incident {incident.id}: {incident.title}")

                # Analyze incident with Azure OpenAI
                decision = await self.analyze_incident_with_azure_ai(incident.title, incident.description)

                action = decision.get("action", "escalate")
                reason = decision.get("reason", "")
                severity = decision.get("severity", "P3")

                logger.info(f"Decision for incident {incident.id}: {action} (severity: {severity})")

                # Execute action based on AI decision
                if action == "alert":
                    alert_message = f"ALERT: Incident {incident.id} ({severity}) - {incident.title}. Reason: {reason}"
                    result = await self.trigger_alert(alert_message)
                    actions_taken.append({"incident_id": incident.id, "action": "alert", "result": result})

                elif action == "fix":
                    fix_description = f"Automated fix for {incident.title}: {reason}"
                    result = await self.trigger_fix(incident.id, fix_description)
                    actions_taken.append({"incident_id": incident.id, "action": "fix", "result": result})

                elif action == "escalate":
                    logger.info(f"Escalating incident {incident.id} for manual review: {reason}")
                    
                    # Send notifications for escalated incidents
                    email_subject = f"🚨 INCIDENT ESCALATED: {incident.title} ({severity})"
                    email_body = f"""
                    <h2 style="color: #d32f2f;">Incident Escalation Alert</h2>
                    <p><strong>Incident ID:</strong> {incident.incident_id}</p>
                    <p><strong>Title:</strong> {incident.title}</p>
                    <p><strong>Description:</strong> {incident.description}</p>
                    <p><strong>Severity:</strong> <span style="color: #d32f2f; font-weight: bold;">{severity}</span></p>
                    <p><strong>Service Impacted:</strong> {incident.service_impacted}</p>
                    <p><strong>Affected Users:</strong> {incident.affected_users}</p>
                    <p><strong>AI Analysis:</strong> {reason}</p>
                    <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
                    <p style="color: #666;">This incident requires immediate manual review and action.</p>
                    """
                    
                    slack_message = f"*Incident ID:* {incident.incident_id}\n*Title:* {incident.title}\n*Severity:* {severity}\n*Service:* {incident.service_impacted}\n*Affected Users:* {incident.affected_users}\n*Analysis:* {reason}"
                    
                    # Send email notification
                    await self.send_email_notification(email_subject, email_body)
                    
                    # Send Slack notification
                    await self.send_slack_notification(slack_message, incident.title, severity)
                    
                    actions_taken.append({
                        "incident_id": incident.id,
                        "action": "escalate",
                        "reason": reason,
                        "notifications_sent": ["email", "slack"]
                    })

            workflow_summary = f"Agent workflow completed. Processed {len(recent_incidents)} incidents. Actions taken: {len(actions_taken)}"
            logger.info(workflow_summary)

            return json.dumps({
                "status": "completed",
                "incidents_processed": len(recent_incidents),
                "actions_taken": actions_taken,
                "summary": workflow_summary
            }, indent=2)

        except Exception as e:
            logger.error(f"Error in agent workflow: {e}", exc_info=True)
            return json.dumps({"status": "error", "message": str(e)})
