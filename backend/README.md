# Choreify Backend (FastAPI)

This backend powers households, chores, submissions, tokens, shop items, and
subscription trials.

## Stack
- Python + FastAPI
- SQLAlchemy
- SQLite for local dev (Postgres supported via DATABASE_URL)

## Setup
1) Create a virtual environment (optional).
2) Install dependencies:
   - `pip install -r requirements.txt`
3) Run the server:
   - `uvicorn app.main:app --reload`

## Environment variables
All config uses the `CHOREIFY_` prefix.

- `CHOREIFY_DATABASE_URL` (default: `sqlite:///./choreify.db`)
- `CHOREIFY_TRIAL_DAYS` (default: `14`)
- `CHOREIFY_SUBSCRIPTION_PRICE_USD` (default: `17`)

## Notes
- Authentication is not implemented yet.
- Endpoints are open for initial development.
- Kids are first-class users and can sign in on their own devices once auth is
  added.
