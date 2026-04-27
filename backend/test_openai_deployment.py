import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
key = os.getenv("AZURE_OPENAI_KEY")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

if not (endpoint and key and deployment):
    print("Azure OpenAI config missing in environment (.env).\nEnsure AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, AZURE_OPENAI_DEPLOYMENT are set.")
    raise SystemExit(1)

# Normalize endpoint (no trailing slash)
endpoint = endpoint.rstrip('/')

url = f"{endpoint}/openai/deployments/{deployment}/chat/completions?api-version=2024-02-15-preview"

headers = {
    "Content-Type": "application/json",
    "api-key": key
}

payload = {
    "messages": [
        {"role": "system", "content": "You are a test assistant."},
        {"role": "user", "content": "Say hello."}
    ],
    "temperature": 0,
    "max_tokens": 16
}

print(f"Calling Azure OpenAI deployment '{deployment}' at: {url}")
try:
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    print(f"Status: {resp.status_code}")
    try:
        print(json.dumps(resp.json(), indent=2))
    except Exception:
        print(resp.text)
except Exception as e:
    print("Request failed:", type(e).__name__, str(e))
