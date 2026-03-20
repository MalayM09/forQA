# Freshdesk Ticket Lookup

Internal tool to process a cases CSV and generate a downloadable Excel file featuring clickable Freshdesk ticket URLs.

## Quick Start (Docker)

```bash
git clone <repo>
cd freshdesk-lookup
docker compose up --build
```

Open http://localhost:5173

## Local Dev (no Docker)

### Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## Deployment

| Service | What |
|---------|------|
| **Vercel** | Frontend static site |
| **Railway** | Backend FastAPI + persistent SQLite |

Set `VITE_API_BASE_URL` on Vercel and `ALLOWED_ORIGINS` on Railway to match each other.

## Environment Variables

### Backend
| Var | Default | Description |
|-----|---------|-------------|
| `DATABASE_URL` | `./data/db.sqlite3` | Path to SQLite file |
| `ALLOWED_ORIGINS` | `http://localhost:5173` | Comma-separated CORS origins |

### Frontend
| Var | Default | Description |
|-----|---------|-------------|
| `VITE_API_BASE_URL` | `http://localhost:8000` | Backend base URL |
