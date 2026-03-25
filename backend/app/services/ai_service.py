import os
import logging
from typing import Optional, Dict, Any
import openai

from app.services.mock_ai_service import MockAIService

logger = logging.getLogger(__name__)

class AIService:
    _instance: Optional["AIService"] = None

    @classmethod
    def initialize(cls, openai_api_key: str = None):
        if cls._instance is None:
            cls._instance = cls(openai_api_key)
        return cls._instance

    def __init__(self, openai_api_key: str = None):
        self._model_type = "mock"
        self._mock = MockAIService.initialize()
        self._initialize_model(openai_api_key)

    def _initialize_model(self, openai_api_key: str = None):
        """Initialize OpenAI with safe fallback to mock"""
        try:
            api_key = openai_api_key or os.getenv("OPENAI_API_KEY")

            if not api_key:
                raise ValueError("No OpenAI API key provided")

            openai.api_key = api_key
            self._model_type = "openai"
            logger.info("✓ OpenAI initialized")

        except Exception as e:
            logger.warning(f"⚠️ Using mock AI service: {e}")
            self._model_type = "mock"

    # -------------------------------------------------
    # PUBLIC METHODS (USED BY ROUTERS)
    # -------------------------------------------------

    def analyze_incident(self, title: str, description: str) -> Dict[str, Any]:
        """Analyze incident with OpenAI or Mock fallback"""

        if self._model_type == "mock":
            return self._mock.analyze_incident(title, description)

        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an incident analysis assistant."
                    },
                    {
                        "role": "user",
                        "content": f"Title: {title}\nDescription: {description}"
                    }
                ],
                temperature=0.3
            )

            return {
                "analysis": response.choices[0].message.content,
                "confidence": 0.95,
                "source": "openai"
            }

        except Exception as e:
            logger.error(f"OpenAI error: {e}. Falling back to mock.")
            return self._mock.analyze_incident(title, description)

    # -------------------------------------------------
    # INTERNAL HELPERS (ROUTERS EXPECT THESE)
    # -------------------------------------------------

    def _generate_solutions(self, description: str, category: str):
        return self._mock._generate_solutions(description, category)

    def _classify_incident(self, text: str):
        return self._mock._classify_incident(text)

    def _find_similar_incidents(self, embedding, limit):
        return self._mock._find_similar_incidents(embedding, limit)
