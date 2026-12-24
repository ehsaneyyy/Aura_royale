# Aura Royale

Luxury perfume storefront.

## Stack

- Frontend: Next.js, TypeScript, Tailwind CSS, shadcn/ui
- Backend: FastAPI, SQLModel, Alembic
- Database: Neon Postgres
- Payments: Razorpay
- Hosting: Vercel and Render

## Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`, and health checks are available at `http://localhost:8000/health`.

## Frontend

```powershell
cd frontend
npm install
Copy-Item .env.local.example .env.local
npm run dev
```

The storefront runs at `http://localhost:3000`. Keep the backend running on port `8000` while developing locally.

```powershell
npm run lint
npm run build
```
