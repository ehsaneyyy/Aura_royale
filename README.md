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
uvicorn app.main:app --reload