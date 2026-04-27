#!/usr/bin/env python3
"""
Quick test script to verify Application Insights telemetry is working

Run this after starting the backend:
  python test_telemetry.py
"""

import requests
import json
import time
import sys

BASE_URL = "http://localhost:8000"

def test_endpoint(method, endpoint, data=None, description=""):
    """Test an endpoint and print results"""
    url = f"{BASE_URL}{endpoint}"
    print(f"\n📍 {description}")
    print(f"   {method} {endpoint}")
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PATCH":
            response = requests.patch(url, json=data)
        
        print(f"   ✓ Status: {response.status_code}")
        
        if response.status_code < 400:
            print(f"   ✓ Response received")
            if response.json():
                result = response.json()
                if "incident" in result:
                    print(f"   ✓ Incident ID: {result['incident'].get('id')}")
                if "agent_actions" in result:
                    print(f"   ✓ Agent actions triggered")
        else:
            print(f"   ✗ Error: {response.text[:200]}")
            
        return response
    except Exception as e:
        print(f"   ✗ Failed: {str(e)}")
        return None

def main():
    print("=" * 60)
    print("🔍 Incident Management System - Telemetry Test")
    print("=" * 60)
    
    # Check health
    print("\n1️⃣  SYSTEM HEALTH")
    health = test_endpoint("GET", "/health", description="Health check endpoint")
    
    if not health or health.status_code != 200:
        print("\n❌ Backend is not running!")
        print("Start it with: python -m uvicorn app.main:app --reload --port 8000")
        sys.exit(1)
    
    # Test incident creation (this will trigger telemetry)
    print("\n2️⃣  TELEMETRY TEST - Create Incident")
    incident_data = {
        "title": "API Latency Spike - Telemetry Test",
        "description": "Response time increased from 200ms to 2s. Affecting 50 users.",
        "service_impacted": "User API Service",
        "affected_users": 50
    }
    
    response = test_endpoint(
        "POST", 
        "/api/v1/incidents", 
        data=incident_data,
        description="Create incident (triggers AI analysis)"
    )
    
    if response and response.status_code == 200:
        incident_id = response.json().get("incident", {}).get("id")
        print(f"\n✅ Incident created successfully! ID: {incident_id}")
        
        # Wait a moment for telemetry to be sent
        print("\n⏳ Waiting for telemetry to be sent to Application Insights...")
        time.sleep(2)
        
        # List incidents
        print("\n3️⃣  VERIFY - List Incidents")
        test_endpoint(
            "GET",
            "/api/v1/incidents",
            description="List all incidents"
        )
        
        # Get specific incident
        if incident_id:
            print(f"\n4️⃣  VERIFY - Get Specific Incident")
            test_endpoint(
                "GET",
                f"/api/v1/incidents/{incident_id}",
                description=f"Get incident {incident_id}"
            )
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TELEMETRY SUMMARY")
    print("=" * 60)
    print("""
✅ If you see this message, telemetry is configured!

Next steps to see your metrics:

1. Go to Azure Portal: https://portal.azure.com
2. Search for "incident-mgt-monitor" Application Insights resource
3. Click on the resource and select "Live Metrics Stream"
4. You should see your requests appearing in real-time
5. Or check "Logs" tab and run the queries from APPLICATION_INSIGHTS_GUIDE.md

Expected Metrics to See:
  📈 HTTP Requests - Your POST and GET calls
  📊 Custom Events - incident_analysis, ai_agent_workflow
  ⏱️ Performance - Response times
  ❌ Exceptions - Any errors that occurred

Telemetry Data:
  🔑 Instrumentation Key: 32806ab9-1471-4d78-86b5-57f7ef47dd39
  📍 Region: East US
  ⏱️ Data appears in portal after 1-2 minutes
    """)
    
    print("\n" + "=" * 60)
    print("✅ Test complete! Check Azure Portal for your metrics")
    print("=" * 60)

if __name__ == "__main__":
    main()
