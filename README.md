# AI Incident Management System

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

### 3. Running Locally (Without Docker)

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
