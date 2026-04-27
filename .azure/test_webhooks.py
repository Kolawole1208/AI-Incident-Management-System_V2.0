#!/usr/bin/env python3
"""
Webhook Testing Script for Incident Management System

This script tests the Azure Logic Apps and Data Factory webhooks
to ensure they are properly configured and responding.

Usage:
    python test_webhooks.py [--logic-app-url URL] [--fabric-url URL]
"""

import requests
import json
import sys
import argparse
from datetime import datetime
from typing import Optional, Tuple

# ANSI color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    """Print a colored header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def print_success(text: str):
    """Print a success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")

def print_error(text: str):
    """Print an error message"""
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")

def print_warning(text: str):
    """Print a warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.RESET}")

def print_info(text: str):
    """Print an info message"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.RESET}")

def test_logic_app_webhook(url: str) -> Tuple[bool, str]:
    """
    Test the Logic Apps webhook endpoint
    
    Args:
        url: The Logic Apps webhook URL
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    print_header("Testing Logic Apps Alert Webhook")
    
    if not url:
        print_error("Logic Apps webhook URL not provided")
        return False, "No URL provided"
    
    # Test payload
    payload = {
        "message": f"Test Alert - Database Connection Failed at {datetime.now().isoformat()}",
        "type": "alert"
    }
    
    print_info(f"Webhook URL: {url[:80]}...")
    print_info(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        print_info("Sending request...")
        response = requests.post(
            url,
            json=payload,
            timeout=30,
            headers={"Content-Type": "application/json"}
        )
        
        print_info(f"Response Status: {response.status_code}")
        
        if response.status_code in [200, 202]:
            try:
                response_data = response.json()
                print_info(f"Response Body: {json.dumps(response_data, indent=2)}")
            except:
                print_info(f"Response Text: {response.text[:200]}")
            
            print_success("Logic Apps webhook is working!")
            return True, "Logic Apps webhook responded successfully"
        else:
            print_error(f"Webhook returned unexpected status: {response.status_code}")
            print_error(f"Response: {response.text[:200]}")
            return False, f"Status {response.status_code}"
            
    except requests.exceptions.Timeout:
        print_error("Request timed out (30 seconds)")
        return False, "Timeout"
    except requests.exceptions.ConnectionError as e:
        print_error(f"Connection error: {str(e)}")
        return False, f"Connection error: {str(e)}"
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False, str(e)

def test_fabric_webhook(url: str) -> Tuple[bool, str]:
    """
    Test the Fabric/Data Factory webhook endpoint
    
    Args:
        url: The Data Factory webhook URL
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    print_header("Testing Fabric Pipeline Fix Webhook")
    
    if not url:
        print_error("Fabric pipeline webhook URL not provided")
        return False, "No URL provided"
    
    # Test payload
    payload = {
        "incident_id": 1,
        "fix_description": f"Test fix execution - Restart database service",
        "type": "fix",
        "timestamp": datetime.now().isoformat()
    }
    
    print_info(f"Webhook URL: {url[:80]}...")
    print_info(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        print_info("Sending request...")
        response = requests.post(
            url,
            json=payload,
            timeout=30,
            headers={"Content-Type": "application/json"}
        )
        
        print_info(f"Response Status: {response.status_code}")
        
        if response.status_code in [200, 202, 204]:
            try:
                response_data = response.json()
                print_info(f"Response Body: {json.dumps(response_data, indent=2)}")
            except:
                print_info(f"Response Text: {response.text[:200] if response.text else '(empty)'}")
            
            print_success("Fabric pipeline webhook is working!")
            return True, "Fabric webhook responded successfully"
        else:
            print_error(f"Webhook returned unexpected status: {response.status_code}")
            print_error(f"Response: {response.text[:200]}")
            return False, f"Status {response.status_code}"
            
    except requests.exceptions.Timeout:
        print_error("Request timed out (30 seconds)")
        return False, "Timeout"
    except requests.exceptions.ConnectionError as e:
        print_error(f"Connection error: {str(e)}")
        return False, f"Connection error: {str(e)}"
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        return False, str(e)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Test Azure webhooks for incident management system"
    )
    parser.add_argument(
        "--logic-app-url",
        help="Logic Apps webhook URL",
        default=None
    )
    parser.add_argument(
        "--fabric-url",
        help="Fabric pipeline webhook URL",
        default=None
    )
    parser.add_argument(
        "--from-env",
        action="store_true",
        help="Load URLs from .env file"
    )
    
    args = parser.parse_args()
    
    logic_app_url = args.logic_app_url
    fabric_url = args.fabric_url
    
    # Load from .env if requested
    if args.from_env:
        try:
            from dotenv import load_dotenv
            import os
            load_dotenv("backend/.env")
            logic_app_url = logic_app_url or os.getenv("LOGIC_APP_TRIGGER_URL")
            fabric_url = fabric_url or os.getenv("FABRIC_PIPELINE_TRIGGER_URL")
        except ImportError:
            print_warning("python-dotenv not installed. Please provide URLs via arguments.")
    
    print_header("Incident Management System - Webhook Testing")
    
    results = []
    
    # Test Logic Apps
    if logic_app_url:
        success, message = test_logic_app_webhook(logic_app_url)
        results.append(("Logic Apps", success, message))
    else:
        print_warning("Logic Apps URL not provided (use --logic-app-url or --from-env)")
        results.append(("Logic Apps", False, "URL not provided"))
    
    # Test Fabric
    if fabric_url:
        success, message = test_fabric_webhook(fabric_url)
        results.append(("Fabric Pipeline", success, message))
    else:
        print_warning("Fabric Pipeline URL not provided (use --fabric-url or --from-env)")
        results.append(("Fabric Pipeline", False, "URL not provided"))
    
    # Summary
    print_header("Test Summary")
    all_passed = True
    for name, success, message in results:
        if success:
            print_success(f"{name}: {message}")
        else:
            print_error(f"{name}: {message}")
            all_passed = False
    
    print("")
    if all_passed:
        print_success("All webhooks are working correctly!")
        return 0
    else:
        print_error("Some webhooks are not responding correctly.")
        print_warning("Check the URLs and Azure resource configuration.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
