import os
import logging
import httpx
import json
import re
from typing import List, Dict, Any, Annotated
import openai
from dotenv import load_dotenv
from app.services.ai_service import AIService
from app.models.database import SessionLocal
from app.models.incident import Incident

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
        self.logic_app_url = os.getenv("LOGIC_APP_TRIGGER_URL")
        self.fabric_pipeline_url = os.getenv("FABRIC_PIPELINE_TRIGGER_URL")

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
            logger.error(f"Error calling Azure OpenAI: {e}")
            return {"action": "escalate", "reason": str(e), "severity": "P2"}

    async def trigger_alert(self, message: Annotated[str, "Alert message to send"]) -> str:
        """Trigger an alert via Logic Apps (or mock if URL not configured)"""
        try:
            if not self.logic_app_url:
                # Mock implementation - just log and return success
                logger.info(f"[MOCK] Alert would be sent to Logic App: {message}")
                return f"[MOCK] Alert triggered: {message}"

            payload = {"message": message, "type": "alert"}
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(self.logic_app_url, json=payload)

            if response.status_code == 200:
                return f"Alert triggered successfully: {message}"
            else:
                return f"Failed to trigger alert: {response.status_code} - {response.text}"
        except Exception as e:
            logger.error(f"Error triggering alert: {e}")
            return f"Error triggering alert: {str(e)}"

    async def trigger_fix(self, incident_id: Annotated[int, "ID of the incident to fix"], fix_description: Annotated[str, "Description of the fix to apply"]) -> str:
        """Trigger an automated fix via Fabric pipeline (or mock if URL not configured)"""
        try:
            if not self.fabric_pipeline_url:
                # Mock implementation - just log and return success
                logger.info(f"[MOCK] Fix would be triggered in Fabric for incident {incident_id}: {fix_description}")
                return f"[MOCK] Fix triggered for incident {incident_id}: {fix_description}"

            payload = {
                "incident_id": incident_id,
                "fix_description": fix_description,
                "type": "fix"
            }
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(self.fabric_pipeline_url, json=payload)

            if response.status_code == 200:
                return f"Fix triggered for incident {incident_id}: {fix_description}"
            else:
                return f"Failed to trigger fix: {response.status_code} - {response.text}"
        except Exception as e:
            logger.error(f"Error triggering fix: {e}")
            return f"Error triggering fix: {str(e)}"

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
                    actions_taken.append({"incident_id": incident.id, "action": "escalate", "reason": reason})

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
