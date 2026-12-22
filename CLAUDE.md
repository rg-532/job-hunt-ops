# job-hunt-ops

Personal toolkit for the job search process: collecting job postings, turning them into
deduplicated job listings, analyzing in-demand skills, and managing applications and contacts.

## Purpose

- Primarily serves the owner's own job search.
- Also a portfolio/CV project: a place to show backend infrastructure, CI/CD and DevOps work.
  Favor clean architecture, tests, and real deployment tooling over quick hacks.
- Built iteratively: the next feature is whichever one the owner needs most at the time. Don't
  scaffold features that haven't been picked yet.

## Roadmap (see README.md for the public version)

1. **Job posting ingestion**: generic API/CLI for adding job postings and referrer/contact info.
2. **Deduplication**: group raw postings into job listings. The same job can be reposted, posted
   again by recruitment agencies, or slightly rephrased, so matching must be fuzzy.
3. **Skill extraction** (later): a user-maintained dictionary of skills plus aliases, detected in
   job descriptions, so the user can see what's in demand and build their own trends.
4. **Search**: find jobs by company, position type, etc.
5. Optional: resume building from user-provided pieces, chosen by the skills a listing asks for.
6. Optional: match scoring between the user's profile and a job.
7. Optional: application management (status tracking, contacts per application).

## Public vs. private (important)

The repo is pushed to a **public** GitHub remote. Some data-collection tooling is private and
lives in gitignored paths; its details are in `CLAUDE.local.md` (untracked). Rules:

- Never mention specific third-party platforms' data collection in tracked files, commits, PRs,
  or issues. Public code only exposes generic ingestion interfaces.
- Public code must not depend on anything under gitignored private paths.
- Never commit collected data (postings, contacts, people's names).

## Layout

- `src/jobhunt/`: FastAPI app. `models.py` (SQLAlchemy), `schemas.py` (Pydantic), `api/` (routers),
  `db.py` (engine + per-request session dependency), `config.py` (`JOBHUNT_*` env settings).
- `migrations/`: Alembic; manages only the `public` schema. Generated migrations are auto-fixed and
  formatted by ruff (post-write hooks in `alembic.ini`).
- `tests/`: pytest; `conftest.py` starts Postgres with Testcontainers and applies the real migrations.
- `compose.yaml`: `db` (Postgres 18, host port 5433), `migrate` (one-shot), `api` (host port 8010).
  Port 8000 is taken by another local project.

## Commands

- `uv run pytest`, `uv run ruff check . && uv run ruff format .`
- `docker compose up -d --build` (stack), `uv run alembic revision --autogenerate -m "..."`

## Conventions

- Python 3.14, managed with uv. Sync SQLAlchemy 2 + psycopg 3.
- Postings are keyed by `source` + `source_id`; `POST /postings` upserts (nulls don't erase stored
  values, `attributes` is merged, first/last seen widen).
- Typing: import names that exist in both `typing` and `collections.abc` from `collections.abc`.
