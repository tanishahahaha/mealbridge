# MealBridge — Food Surplus Rescue Platform

MealBridge connects food providers with nearby NGOs/recipients and coordinates food-rescue deliveries. The project includes a React frontend, FastAPI backend, SQLite-by-default persistence (or Supabase PostgreSQL through a DB connection string), and a synthetic ML food-waste prediction pipeline.

## Start locally (no Supabase keys needed)

### 1. Backend
From the project root:

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
python backend/seed.py
uvicorn backend.app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### 2. Frontend
Open another terminal from the project root:
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Open the Vite URL shown in the terminal (normally http://localhost:5173).

## Demo sign-in
The login page has instant demo-role access (Provider, NGO, Partner, Admin) for UI preview. For API-connected authentication, register/login with the form.

Seeded demo accounts (password: `mealbridge123`):
- `provider@mealbridge.local`
- `ngo@mealbridge.local`
- `partner@mealbridge.local`
- `admin@mealbridge.local`

## Supabase setup (optional)
MealBridge can use Supabase PostgreSQL as the backend database; local SQLite is the default so the app runs without credentials.
1. Create a Supabase project.
2. Open **Project Settings → Database → Connection string** and copy the Postgres connection string.
3. Edit `backend/.env`, replacing the default `DATABASE_URL` with a URL in this form:
   ```
   DATABASE_URL=postgresql+psycopg://postgres:YOUR_DB_PASSWORD@db.PROJECT_REF.supabase.co:5432/postgres
   ```
   If using Supabase's pooler, use the pooler host/port from the dashboard and keep the `postgresql+psycopg://` driver prefix.
4. Set a long random `JWT_SECRET` and, if the frontend is hosted elsewhere, update `FRONTEND_ORIGIN`.
5. Restart the backend. Tables are created automatically at startup; run `python backend/seed.py` to add demo data.

**Note:** The backend connects to Supabase's PostgreSQL database using the database connection string. Supabase anon/service-role API keys are not required for this backend connection. Do not share or commit your database password/JWT secret.

## ML model
Files in `ml/` generate synthetic food-waste history, train an XGBoost model, and perform inference. The bundled `risk_model.joblib` is trained on synthetic data only.

```bash
python -m ml.make_data
python -m ml.train --data ml/data/synthetic_waste_history.csv --model ml/risk_model.joblib
```
Waste risk API: `POST http://localhost:8000/ml/waste-risk` with JSON:
```json
{"planned_plates": 300, "target_date": "2026-11-26", "leftover_last_7_avg": 24}
```

## API endpoints
- `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- `GET /listings`, `POST /listings`, `GET /provider/listings`
- `POST /claims/{listing_id}`, `GET /claims`
- `GET /deliveries`, `PATCH /deliveries/{delivery_id}/status`
- `GET /admin/map`, `GET /impact`, `POST /contact`
- `POST /ml/waste-risk`

## Notes
- Demo metrics and demo users are clearly identified as sample content.
- Food/NGO matching is transparent and intended for prototype demonstration; production matching needs vetted data and food-safety policies.
- `.env`, local DB files, `node_modules`, and `dist` are ignored by Git.
