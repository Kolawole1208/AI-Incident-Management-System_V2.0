from typing import Dict, Any
import random

class MockAIService:
    _instance = None

    @classmethod
    def initialize(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def analyze_incident(self, title: str, description: str) -> Dict[str, Any]:
        """Mock AI analysis for testing"""

        categories = ["network", "application", "database", "security", "infrastructure"]
        category = random.choice(categories)

        return {
            "ai_category": category,
            "ai_confidence": round(random.uniform(0.7, 0.95), 2),
            "ai_priority_score": random.randint(30, 95),
            "ai_tags": [
                "urgent" if "urgent" in description.lower() else "normal",
                category,
                "incident"
            ],
            "ai_similar_incidents": [
                {
                    "id": "INC-20240101-ABC123",
                    "title": "Similar network issue",
                    "similarity": 0.85
                },
                {
                    "id": "INC-20240102-DEF456",
                    "title": "Related application error",
                    "similarity": 0.72
                }
            ],
            "ai_suggested_solutions": self._generate_solutions(description, category),
            "ai_severity": random.choice(["P1", "P2", "P3", "P4"]),
            "source": "mock"
        }

    def _generate_solutions(self, description: str, category: str):
        return [
            f"Check {category} logs",
            "Restart the service",
            "Verify connectivity",
            "Review recent changes"
        ]

    def _classify_incident(self, text: str):
        categories = ["network", "application", "database", "security", "infrastructure"]
        return random.choice(categories)

    def _find_similar_incidents(self, embedding, limit):
        return []
