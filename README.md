# zuitr

A purchase-recommendation engine for electric guitars. The buyer answers a
short questionnaire and gets a shortlist they can afford, with a plain
reason beside each instrument for why it is there.

Built for the Higher Diploma in Science in Computing project module.

## Requirements

* Python 3.10 or newer (3.12 recommended; macOS system Python 3.9 is
  end-of-life and several dependencies no longer publish wheels for it)
* PostgreSQL 14 or newer
* Node 18 or newer, for the frontend

## Setting up

    brew install python@3.12          # macOS, if needed

    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Create the role and the database once:

    createuser -P zuitr_db_user       # type a password when prompted
    psql -d postgres -f postgres/bootstrap.sql

Copy the environment template and fill in that password:

    cp .env.example .env

`.env` is git-ignored and is the only place credentials belong.

## Building the database

    ./postgres/rebuild.sh

Drops the database and rebuilds it from `postgres/schema.sql` and
`postgres/seed.sql`. While the project has no data worth keeping this is
how a schema change is applied; migrations replace it later.

## Running it

Two terminals.

    cd backend && python3 wsgi.py          # API on http://localhost:5001

    cd frontend && npm install && npm run dev   # http://localhost:5173

Vite proxies `/api` to Flask, so the browser sees a single origin.

## Running the tests

    cd backend
    python -m pytest -q

The engine tests need no database: the business rules are pure functions
over the domain types, and the repository is an interface the tests
satisfy with an in-memory implementation. The tests in
`test_repository_postgres.py` and `test_story_one_acceptance.py` do need a
seeded database and skip themselves with a message when there is not one.

`test_story_one_acceptance.py` is the one that says user story 1 is
finished: it drives the real Flask app against the real database and
checks the journey in the story's own terms.

## Layout

    postgres/       bootstrap, schema, seed and the rebuild script
    backend/
      src/zuitr/
        domain/     models and the business rules -- no SQL, no framework
        repository/ the catalogue interface and its PostgreSQL implementation
        api/        the Flask routes
      tests/
    frontend/       the React client

## Catalogue data

Every guitar carries a `source_url` and a `spec_checked_at` date. Prices
were read from the cited retailer page on that date and go stale; re-check
before any demonstration. `postgres/seed.sql` records which columns are
taken from the retailer and which are editorial judgement.
