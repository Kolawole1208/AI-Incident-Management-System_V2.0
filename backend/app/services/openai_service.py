import openai
import os
from typing import Optional, Dict, Any
import json

class OpenAIService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "your-api-key-here")
        self.client = openai.OpenAI(api_key=self.api_key)
        
    async def chat_completion(self, system_prompt: str, user_message: str, 
                            temperature: float = 0.7) -> str:
        """
        Get chat completion from OpenAI
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",  # or gpt-3.5-turbo for cost savings
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=temperature,
                max_tokens=500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            # Fallback to a simple rule-based response
            return self._fallback_response(user_message)
    
    def _fallback_response(self, question: str) -> str:
        """Fallback when OpenAI is unavailable"""
        question_lower = question.lower()
        
        if any(word in question_lower for word in ["severity", "p1", "p2", "p3", "p4"]):
            return "Severity levels indicate impact: P1 (Critical) - Service down; P2 (High) - Major issues; P3 (Medium) - Minor issues; P4 (Low) - Cosmetic issues."
        
        elif any(word in question_lower for word in ["create", "new", "report"]):
            return "To create an incident: 1. Click 'Report New Incident' 2. Fill title, description 3. Specify service impacted 4. Enter affected users 5. Submit for AI analysis."
        
        elif "ai" in question_lower and "analy" in question_lower:
            return "AI analyzes incidents by: 1. Understanding description 2. Categorizing (infrastructure/network/etc) 3. Assessing impact 4. Assigning severity 5. Suggesting solutions."
        
        return "I can help with: incident creation, severity levels, AI analysis, priority scoring, and system usage. What would you like to know?"
    
    async def analyze_incident_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze incident text for classification
        """
        prompt = f"""
        Analyze this incident description and return JSON:
        {text}
        
        Return JSON with: category, severity (P1-P4), priority_score (0-100), 
        confidence (0.0-1.0), and suggested_solutions array.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an incident classification AI. Return valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            return {
                "category": "unknown",
                "severity": "P3",
                "priority_score": 50,
                "confidence": 0.5,
                "suggested_solutions": ["Check logs", "Restart service"]
            }