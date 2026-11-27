# MealBridge API

## Run locally
1. `cd backend`
2. `python -m venv .venv` then activate it.
3. `pip install -r requirements.txt`
4. `cp .env.example .env` (SQLite is the default; no secret setup required for local demo)
5. `python seed.py`
6. `uvicorn app.main:app --reload --port 8000`

Swagger docs: http://localhost:8000/docs

Demo accounts (all use `mealbridge123`):
- provider@mealbridge.local
- ngo@mealbridge.local
- partner@mealbridge.local
- admin@mealbridge.local

For Supabase: create a Supabase project, go to Project Settings > Database, copy the Postgres connection string, and set `DATABASE_URL` in `.env` to `postgresql+psycopg://...`. Supabase's DB password is required, not the anon key. The API stores app users in its own `users` table (password hashes) and uses JWT for app auth.
