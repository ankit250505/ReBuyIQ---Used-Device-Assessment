# ReBuyIQ

ReBuyIQ is a rule-based expert system for evaluating second-hand smartphones
and laptops.

## Backend startup

From the repository root, create and activate a virtual environment, install
the dependencies, and start FastAPI:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API is available at `http://localhost:8000`, with interactive
documentation at `http://localhost:8000/docs`.

For a non-development process, omit `--reload` and bind to the required
interface:

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Frontend startup

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

Start the backend first. Vite proxies same-origin `/api` requests to
`http://127.0.0.1:8000`, including when serving a production preview. Set
`VITE_API_URL` in `frontend/.env.local` only when the API is hosted elsewhere:

```text
VITE_API_URL=https://api.example.com/api
```

Vite embeds this value at build time, so set it before `npm run build`.
The Docker frontend proxies `/api` to the backend service by default.

## Production CORS

Configure `CORS_ORIGINS` as a comma-separated list of the exact frontend
origins that should access the API. Do not use `*` with credentials enabled.

```powershell
$env:CORS_ORIGINS = "https://app.example.com"
$env:DATABASE_PATH = "C:\data\rebuyiq.db"
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Docker Compose

Create a `.env` file beside `docker-compose.yml` for deployment-specific
values:

```text
CORS_ORIGINS=https://app.example.com
VITE_API_URL=https://api.example.com/api
DATABASE_PATH=/data/rebuyiq.db
```

Then build and start both services:

```powershell
docker compose up --build -d
```

The frontend is served on port `8080` and the API on port `8000` by default.
The SQLite database is stored in the `rebuyiq-data` named volume.
