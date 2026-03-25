from fastapi.testclient import TestClient
from app.main import app
import os
import pytest

# Ensure we use mock AI service for tests
os.environ["OPENAI_API_KEY"] = ""

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "operational"

def test_create_incident():
    response = client.post(
        "/api/v1/incidents/",
        json={
            "title": "Test Incident",
            "description": "This is a test incident",
            "service_impacted": "Test Service",
            "affected_users": 10
        }
    )
    # Check if creation is successful (200 or 201)
    assert response.status_code in [200, 201]
    data = response.json()
    
    # Handle different response structures based on backend implementation
    if "incident" in data:
        incident = data["incident"]
    else:
        incident = data
        
    assert incident["title"] == "Test Incident"
    assert incident["service_impacted"] == "Test Service"
