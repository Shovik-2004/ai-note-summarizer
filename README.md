# AI Note Summarizer

An MVP AI-powered note-taking application for students, professionals, and researchers who need to capture long notes and quickly revisit the main ideas.

The app lets a user log in with mocked authentication, paste or upload a text note, generate an AI-style summary, and view/search previous notes from a dashboard.

## Key Value

> Upload or paste a note and quickly get a summary so you can revisit the main ideas without reading everything again.

## Features

- Mock login flow for demo users
- Dashboard for creating and reviewing notes
- Paste long-form note text
- Upload `.txt` notes
- Generate a concise summary for each note
- Store original notes and summaries in a database
- View previous notes
- Search saved notes by title, content, or summary
- Optional PostgreSQL setup with Docker Compose
- LangChain-compatible LLM integration with a local fallback summarizer

## Tech Stack

### Backend

- FastAPI
- SQLAlchemy
- Pydantic Settings
- PostgreSQL using `psycopg`
- SQLite fallback for local demos
- LangChain with OpenAI-compatible LLM endpoints

### Frontend

- React
- Vite
- Lucide React icons
- Plain CSS

### Database

- PostgreSQL for the intended production-like setup
- SQLite fallback when `DATABASE_URL` is not changed

## Architecture

```text
[React + Vite Frontend]
          |
          | HTTP / JSON / multipart upload
          v
[FastAPI Backend]
          |
          | SQLAlchemy ORM
          v
[PostgreSQL or SQLite]

[FastAPI Backend]
          |
          | LangChain, when configured
          v
[OpenAI-compatible LLM Provider]
```

The backend exposes REST endpoints for authentication, note creation, upload, listing, retrieval, and search. When a note is created, the backend sends the note content to the summarizer service. If LLM credentials are configured, the service uses LangChain. If not, it uses a deterministic local extractive fallback so the MVP still works without paid API access.

## Project Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── services/
│   │       └── summarizer.py
│   ├── tests/
│   │   └── test_summarizer.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── index.html
│   ├── package.json
│   └── package-lock.json
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- npm
- Docker, optional for PostgreSQL

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Shovik-2004/ai-note-summarizer.git
cd ai-note-summarizer
```

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API will run at:

```text
http://127.0.0.1:8000
```

Interactive API docs are available at:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Open a second terminal:

```bash
cd frontend
npm install
npm run dev -- --port 5173
```

The frontend will run at:

```text
http://localhost:5173
```

## Database Setup

By default, the backend uses SQLite:

```env
DATABASE_URL=sqlite:///./notes.db
```

This is useful for quick demos because no database server is required.

To use PostgreSQL, start the provided Docker service:

```bash
docker compose up -d postgres
```

Then update `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://notes:notes@localhost:5432/notes_db
```

The backend creates the required tables on startup.

## LLM and LangChain Configuration

The app is designed to work with OpenAI-compatible endpoints through LangChain. This includes providers such as NVIDIA NIM when an API key and model are available.

Example `backend/.env` configuration:

```env
LLM_PROVIDER=openai-compatible
LLM_BASE_URL=https://integrate.api.nvidia.com/v1
LLM_API_KEY=your_api_key_here
LLM_MODEL=meta/llama-3.1-8b-instruct
```

If these values are left empty, the backend automatically uses the local fallback summarizer. This keeps the app usable for demos, tests, and offline development.

## Environment Variables

Backend variables are defined in `backend/.env.example`:

| Variable | Purpose | Default |
| --- | --- | --- |
| `APP_NAME` | FastAPI app name | `AI Note Summarizer` |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./notes.db` |
| `CORS_ORIGINS` | Allowed frontend origins | `http://localhost:5173,http://127.0.0.1:5173` |
| `LLM_PROVIDER` | Set to `openai-compatible` to enable LangChain LLM calls | empty |
| `LLM_BASE_URL` | OpenAI-compatible API base URL | empty |
| `LLM_API_KEY` | Provider API key | empty |
| `LLM_MODEL` | Model identifier | empty |

Frontend variable:

| Variable | Purpose | Default |
| --- | --- | --- |
| `VITE_API_URL` | Backend API URL | `http://localhost:8000` |

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Health check |
| `POST` | `/auth/login` | Mock login |
| `POST` | `/notes` | Create a note from pasted text |
| `POST` | `/notes/upload` | Upload a `.txt` note |
| `GET` | `/notes` | List previous notes for an owner |
| `GET` | `/notes/search?q=...` | Search notes |
| `GET` | `/notes/{note_id}` | Get a single note |

## Example API Request

```bash
curl -X POST http://127.0.0.1:8000/notes \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "demo",
    "title": "Lecture notes",
    "content": "Students often collect long notes during lectures and research sessions. Summaries help users revisit the main ideas without rereading every paragraph."
  }'
```

## Testing

Run backend tests:

```bash
cd backend
../venv/bin/python -m pytest
```

If you created a backend-local virtual environment instead, use:

```bash
python -m pytest
```

Build the frontend:

```bash
cd frontend
npm run build
```

## User Flow

```text
[Login Page] -> [Dashboard]
                  ├── Upload or paste note
                  ├── View generated summary
                  ├── Open previous notes
                  └── Search saved notes
```

## Notes and Limitations

- Authentication is mocked for MVP simplicity.
- Pinecone/vector search is not implemented in this version.
- The fallback summarizer is extractive and deterministic; configure an LLM provider for stronger summaries.
- Uploaded files must be UTF-8 `.txt` files.

## Future Improvements

- Real authentication with JWT/session management
- Pinecone or pgvector semantic search
- Rich text note editor
- PDF/DOCX import
- Summary style options
- User-specific database ownership and authorization
- Deployment configuration for cloud hosting

