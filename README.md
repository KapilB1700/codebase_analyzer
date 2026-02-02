# Multi-Agent Code Analysis & Documentation System

Complete production-ready system for AI-powered code analysis and documentation generation.

## Features

- **User Authentication**: JWT-based auth with role management (User, Admin)
- **Project Management**: ZIP upload or GitHub repository ingestion
- **Intelligent Preprocessing**: Language/framework detection, semantic code chunking
- **Multi-Agent Analysis**: 
  - Repository Structure Agent
  - API Extraction Agent
  - Dependency & Framework Agent
  - Web Research Agent
  - SDE Documentation Agent
  - PM Documentation Agent
- **Real-Time Progress**: Live SSE streaming of analysis progress
- **Pause/Resume**: Stateful analysis with checkpointing
- **Interactive Q&A**: Ask questions during or after analysis
- **Context Injection**: Add information mid-analysis
- **Documentation Generation**: Persona-specific (SDE/PM) with Mermaid diagrams
- **Full Observability**: 100% OpenAI call tracing via Langfuse
- **Admin Dashboard**: User/project management and metrics

## Tech Stack

- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: Streamlit
- **Database**: PostgreSQL with pgvector
- **ORM**: SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **AI/LLM**: OpenAI API (GPT-4, embeddings)
- **Orchestration**: LangGraph
- **Observability**: Langfuse
- **Diagrams**: Mermaid

## Setup

### Prerequisites

- Docker & Docker Compose
- OpenAI API key
- Langfuse account (public & secret keys)

### Environment Variables

Create `.env` files in both `backend/` and root directory:

```bash
# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@postgres:5432/codeanalysis

# JWT
SECRET_KEY=your-very-secure-secret-key-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# OpenAI
OPENAI_API_KEY=sk-your-openai-api-key

# Langfuse
LANGFUSE_PUBLIC_KEY=pk-lf-your-public-key
LANGFUSE_SECRET_KEY=sk-lf-your-secret-key
LANGFUSE_HOST=https://cloud.langfuse.com

# Upload
MAX_UPLOAD_SIZE_MB=100
UPLOAD_DIR=./uploads

# App
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_URL=http://localhost:8501


Complete Setup & Startup Commands

ONE-TIME SETUP (Run Once)
1. From Root Directory (AI_Analyzer_DocGenerator)
PowerShell# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install backend dependencies
pip install -r backend\requirements.txt

# Install frontend dependencies
cd frontend
npm install
cd ..

2. PostgreSQL Database Setup
Open psql (can run from anywhere):
PowerShellpsql -U postgres

Inside psql:
SQL-- Create database
CREATE DATABASE codeanalysis;

-- Connect to it
\c codeanalysis

-- Create enum type
CREATE TYPE userrole AS ENUM ('USER', 'ADMIN');

-- Verify
\dT userrole

-- Exit
\q

3. Run Database Migrations
From backend folder:
PowerShellcd backend
alembic upgrade head
cd ..


🚀 DAILY STARTUP (Every Time You Work)
Terminal 1: Backend Server
From Root Directory (AI_Analyzer_DocGenerator):
PowerShell# Activate virtual environment
.\venv\Scripts\activate

# Start backend
python -m uvicorn backend.app.main:app --reload

Backend will run on: http://localhost:8000

Terminal 2: Frontend Server
From Root Directory (AI_Analyzer_DocGenerator):
PowerShell# Navigate to frontend
cd frontend

# Start frontend
npm run dev

Frontend will run on: http://localhost:5173

🧪 TESTING COMMANDS
Check Backend API
From any browser, visit:

API Docs: http://localhost:8000/docs
Health Check: http://localhost:8000/health

Check Frontend
From any browser, visit:

App: http://localhost:5173
Test signup: http://localhost:5173/signup
Test login: http://localhost:5173/login

Check Database
From any terminal:
PowerShellpsql -U postgres -d codeanalysis

Inside psql:
SQL-- See all tables
\dt

-- Check users
SELECT * FROM users;

-- Check projects
SELECT * FROM projects;

-- Exit
\q


📝 QUICK REFERENCE
Where to run each command:



Command
Directory
Purpose




.\venv\Scripts\activate
Root
Activate Python environment


python -m uvicorn backend.app.main:app --reload
Root
Start backend


cd frontend && npm run dev
Root
Start frontend


alembic upgrade head
backend
Run migrations


psql -U postgres
Any
Connect to database




⚠️ TROUBLESHOOTING
If backend won't start:
PowerShell# Make sure venv is activated (you should see (venv) in prompt)
.\venv\Scripts\activate

# Make sure you're in root directory
cd C:\Users\kbhongale\Downloads\Assignment\AI_Analyzer_DocGenerator

If frontend won't start:
PowerShell# Make sure you're in frontend folder
cd frontend

# Check if node_modules exists
dir node_modules

# If not, reinstall
npm install

If database connection fails:
PowerShell# Check if PostgreSQL is running
psql -U postgres -d codeanalysis

# If it connects, database is up