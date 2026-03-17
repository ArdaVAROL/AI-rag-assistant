# AI RAG Assistant

Minimal full-stack RAG assistant MVP built with FastAPI, PostgreSQL, Ollama, and Next.js.

This project focuses on a clean, interview-friendly architecture:
- upload text documents into collections
- split documents into chunks for retrieval
- ask chat questions against stored content
- generate local LLM responses through Ollama
- inspect retrieval logs and cited chunks

## Tech Stack

- Backend: FastAPI, SQLAlchemy, Alembic
- Database: PostgreSQL
- LLM: Ollama via OpenAI-compatible local API
- Frontend: Next.js

## Current Features

- collections CRUD
- text document upload
- document chunk storage
- chat threads and messages
- simple keyword-based retrieval
- local `llama3.1` responses through Ollama
- retrieval logs with chunk references
- minimal frontend for dashboard, collections, documents, and chat

## Project Structure

```text
backend/
  app/
    api/
    core/
    crud/
    db/
    models/
    schemas/
    services/
  alembic/
frontend/
  src/
    app/
    components/
    lib/
.env.example
README.md
requirements.txt
```

## Requirements

- Python 3.14
- PostgreSQL
- Node.js 20+
- Ollama

## Environment Variables

Create a `.env` file in the project root:

```env
PROJECT_NAME=AI RAG Assistant
API_V1_PREFIX=/api/v1
FRONTEND_ORIGIN=http://localhost:3000

POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=ai_rag_assistant

OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_MODEL=llama3.1
OLLAMA_API_KEY=ollama
```

You can also use `DATABASE_URL` instead of the individual `POSTGRES_*` values.

Create a frontend env file at `frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

## Backend Setup

1. Create a virtual environment:

```bash
python -m venv .venv
```

2. Activate it.

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Make sure PostgreSQL is running and the database exists.

5. Run migrations from the project root:

```bash
alembic upgrade head
```

6. Make sure Ollama is running and the model is available:

```bash
ollama serve
ollama pull llama3.1
```

7. Start the backend:

```bash
uvicorn backend.app.main:app --reload
```

Backend docs:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Frontend Setup

1. Move into the frontend directory:

```bash
cd frontend
```

2. Install dependencies.

Windows PowerShell:

```powershell
npm.cmd install
```

macOS / Linux:

```bash
npm install
```

3. Start the frontend:

Windows PowerShell:

```powershell
npm.cmd run dev
```

macOS / Linux:

```bash
npm run dev
```

Frontend URL:
- `http://localhost:3000`

## Pages

- `/` dashboard
- `/collections` collection creation and listing
- `/documents` document upload and chunk inspection
- `/chat` chat threads, questions, retrieval logs, and cited chunks

## Suggested Test Flow

1. Create a collection.
2. Upload a UTF-8 text document.
3. Open the document detail and confirm chunks were created.
4. Create a chat thread.
5. Ask a question related to the uploaded document.
6. Confirm the assistant response appears.
7. Confirm retrieval logs and cited chunks are visible.

## Notes

- This project is intentionally text-first.
- Embeddings and vector search are not implemented yet.
- Retrieval is intentionally simple to keep the MVP easy to understand.
