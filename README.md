# AI Incident Management System




https://github.com/Kolawole1208/csp_renewal_agentV1.0.git



## Overview
The AI Incident Management System is a modern web application designed to handle, classify, and prioritize incidents intelligently using Artificial Intelligence. With a robust backend built on FastAPI and a reactive frontend using React, this platform streamlines the incident resolution lifecycle by leveraging AI for automated analysis and recommendations.

## Features
- **Intelligent Classification:** Automatically categorizes incidents using AI.
- **Priority Assignment:** AI-driven prioritization ensures critical issues are handled first.
- **Automated Resolution Suggestions:** Generates actionable steps and AI analysis for quick incident resolution.
- **RESTful API:** A fully documented FastAPI backend with automatic Swagger UI documentation.
- **Modern UI:** A responsive, interactive dashboard built with React.
- **Docker Ready:** Containerized for easy deployment using Docker Compose.
- **CI/CD Integrated:** Automated testing and integration pipelines via GitHub Actions.

## Tech Stack
- **Backend:** Python 3, FastAPI, SQLAlchemy, Uvicorn, OpenAI API
- **Frontend:** React (Create React App), Axios
- **Database:** SQLite (default) / Configurable via SQLAlchemy
- **Containerization:** Docker, Docker Compose

## Prerequisites
- **Node.js** (v18 or newer)
- **Python** (v3.10 or newer)
- **Docker** and **Docker Compose** (for containerized deployment)
- **OpenAI API Key**

## Getting Started

### 1. Clone the repository
```bash
git clone <your-repository-url>
cd incident-ai-system
```

### 2. Environment Setup
Create the environment configuration file in the backend directory:
```bash
cd backend
cp .env.example .env
```
Open the `.env` file and make sure to add your `OPENAI_API_KEY`.

#### Azure Configuration for Agentic AI
For the agentic AI features using Microsoft Foundry, Logic Apps, and Fabric, add these environment variables to your `.env` file:

```bash
# OpenAI for fallback or direct calls
OPENAI_API_KEY=your-openai-api-key

# Microsoft Foundry (Azure AI)
FOUNDRY_PROJECT_ENDPOINT=https://your-project.services.ai.azure.com/api/projects/your-project
FOUNDRY_MODEL_DEPLOYMENT_NAME=your-model-deployment

# Azure Logic Apps (for alerts)
LOGIC_APP_TRIGGER_URL=https://your-logic-app-url/triggers/manual/invoke

# Azure Fabric (for automated fixes)
FABRIC_PIPELINE_TRIGGER_URL=https://your-fabric-url/api/pipelines/your-pipeline/runs

# Optional scheduling interval in seconds (default: 900 = 15 minutes)
AGENT_WORKFLOW_INTERVAL_SECONDS=900
```

To set up:
1. **Microsoft Foundry**: Create a Foundry project, deploy a model, and configure the project endpoint.
2. **Logic Apps**: Create a Logic App with an HTTP trigger to receive alerts.
3. **Fabric**: Create a Fabric pipeline or notebook to run automated incident fixes.

### 3. Running Locally (Without Docker)

#### Test the agent workflow manually
After starting the backend, invoke the workflow endpoint manually:

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Then call:

```bash
curl -X POST http://localhost:8000/api/v1/ai/run-agent-workflow
```

If the workflow is configured correctly, you will get a JSON response with the agent result.

#### Autonomous scheduling
The backend will run the agent workflow periodically using the environment variable `AGENT_WORKFLOW_INTERVAL_SECONDS`.

If you want to adjust the interval, update `.env` or `.env.example` and restart the backend.


#### Backend
Open a terminal and navigate to the `backend` folder:
```powershell
cd backend
python -m venv venv

# Windows
.\venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```
*The API will be available at http://localhost:8000. You can view the interactive API docs at http://localhost:8000/docs.*

#### Frontend
Open a new terminal and navigate to the `frontend` folder:
```powershell
cd frontend
npm install
npm start
```
*The frontend application will start at http://localhost:3000.*

### 4. Running with Docker
You can easily spin up the entire application stack using Docker Compose from the root directory:
```bash
docker-compose up --build
```
This will start both the frontend and backend services and link them automatically.

## Testing
The application includes automated tests for both the backend and frontend.
- **Backend Tests:** Run `pytest` within the `backend` directory (ensure your virtual environment is active).
- **Frontend Tests:** Run `npm test` within the `frontend` directory.

## CI/CD Workflow
The project includes a GitHub Actions workflow (`.github/workflows/ci.yml`) that automatically lints the code and runs the test suites on every push or pull request to the main branch.
