import os
import logging
from typing import Optional, Dict, Any
import openai
from dotenv import load_dotenv

from app.services.mock_ai_service import MockAIService

load_dotenv()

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
        self._client = None
        self._deployment = None
        self._initialize_model(openai_api_key)

    def _initialize_model(self, openai_api_key: str = None):
        """Initialize Azure OpenAI or OpenAI with safe fallback to mock"""
        azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        azure_key = os.getenv("AZURE_OPENAI_KEY")
        azure_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

        if azure_endpoint and azure_key and azure_deployment:
            try:
                self._client = openai.AzureOpenAI(
                    azure_endpoint=azure_endpoint,
                    api_key=azure_key,
                    api_version="2024-02-15-preview"
                )
                self._deployment = azure_deployment
                self._model_type = "azure"
                logger.info("✓ Azure OpenAI initialized")
                return
            except Exception as e:
                logger.warning(f"⚠️ Azure OpenAI initialization failed: {e}")

        api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if api_key:
            openai.api_key = api_key
            self._model_type = "openai"
            logger.info("✓ OpenAI initialized")
        else:
            logger.warning("⚠️ No AI configuration found; falling back to mock service")
            self._model_type = "mock"

    # -------------------------------------------------
    # PUBLIC METHODS (USED BY ROUTERS)
    # -------------------------------------------------

    def analyze_incident(self, title: str, description: str) -> Dict[str, Any]:
        """Analyze incident with OpenAI or Mock fallback"""

        if self._model_type == "mock":
            return self._mock.analyze_incident(title, description)

        try:
            if self._model_type == "azure" and self._client and self._deployment:
                response = self._client.chat.completions.create(
                    model=self._deployment,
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
                    temperature=0.3,
                    request_timeout=30
                )
            else:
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
                "source": self._model_type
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
