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

`python -m app.seed` is idempotent: it seeds an empty catalog, or backfills product image URLs when products already exist.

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

## Product images

The nine product images in `frontend/public/images/products` are procedural 4K renders (`3840x4800`), not stock photos. Regenerate them with:

```powershell
pip install -r scripts/requirements.txt
python scripts/generate_product_images.py
```

Pass a slug to re-render a single product, for example `python scripts/generate_product_images.py velvet-oud-car-perfume`.

## Deployment

### Backend on Render

`render.yaml` defines the `aura-royale-api` web service. In Render, create a Blueprint from this repository and set these environment variables:

- `DATABASE_URL`: Neon connection string normalized to `postgresql+asyncpg://USER:PASSWORD@HOST/neondb?ssl=require`. Do not use `sslmode=require` with asyncpg.
- `JWT_SECRET_KEY`: a long random string, for example from `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- `CORS_ORIGINS`: your Vercel URL, for example `https://your-project.vercel.app`. Separate multiple origins with commas.
- `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`: use test keys first, then replace with live keys before launch.
- `RAZORPAY_WEBHOOK_SECRET`: optional; not required for the standard checkout verification flow.
- `ENVIRONMENT`: already set to `production` in `render.yaml`.

The start command runs `alembic upgrade head`, `python -m app.seed`, then Uvicorn. Migrations, seeding, and image URL backfills therefore run automatically on every deploy. The service exposes `/health` for Render health checks. The blueprint starts on the free plan, which spins down after 15 minutes idle and takes about a minute to wake; switch to a paid instance in Render when you need instant response times.

### Frontend on Vercel

Import the repository in Vercel and set the root directory to `frontend`. `frontend/vercel.json` uses `npm install` and `npm run build`. Add the build-time environment variable:

- `NEXT_PUBLIC_API_URL`: `https://<your-render-service>.onrender.com` (the frontend strips trailing slashes, so either form works).

`NEXT_PUBLIC_API_URL` is baked into the frontend at build time. After changing it, redeploy the Vercel project.

### Connect and verify

1. Deploy the backend on Render and wait for `/health` to return `{"status":"ok"}`.
2. Deploy the frontend on Vercel with `NEXT_PUBLIC_API_URL` pointing at the Render URL.
3. Set `CORS_ORIGINS` on Render to the Vercel URL and redeploy the backend if it changed.
4. Run the deployment check:

```powershell
python scripts/verify_deployment.py --frontend https://your-project.vercel.app --api https://your-service.onrender.com
```

5. Complete a Razorpay test checkout in the live storefront, then confirm the order appears under the account's orders and that stock decreased.

### API integration

For local development, `NEXT_PUBLIC_API_URL` lives in `frontend/.env.local` (see `frontend/.env.local.example`). Ensure the backend's `CORS_ORIGINS` includes the frontend origin.
