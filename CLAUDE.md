# job-hunt-ops

Personal toolkit for the job search process: collecting job postings, deduplicating them into
positions, classifying and deciding on them, analyzing in-demand skills, and managing applications
and contacts.

## Purpose

- Primarily serves the owner's own job search.
- Also a portfolio/CV project: a place to show backend infrastructure, CI/CD and DevOps work.
  Favor clean architecture, tests, and real deployment tooling over quick hacks.
- Built iteratively: the next feature is whichever one the owner needs most at the time. Don't
  scaffold features that haven't been picked yet.

## Product design (agreed Dec 2026; README.md has the public write-up)

The owner's flow: capture postings → dedup into positions (never process the same job twice) →
classify (subfield + requirements) → decide (apply / keep for reference / skip) → apply directly
or via a referrer, keeping the contact used.

Principles:

- **Postings are evidence, positions are the job.** `postings` stay close to raw and are rarely
  edited. Many postings → one `position`. Everything the owner classifies or decides lives on the
  position, so a repost or agency copy adds nothing new to classify.
- **Manual first, automation suggests.** Every step works by hand through a review inbox.
  Automation later creates *suggestions* (rows with `pending/accepted/rejected` status), stored
  separately from accepted values: automation never overwrites a manual decision, and acceptance
  rate measures suggestion quality. Use this same pattern for dedup, subfield, requirements.
- **"Reference only" is a real outcome**: the position isn't applied to, but its requirements
  still feed skill trends (trends read every position, not just applied ones).
- **Two kinds of "queue"**: the owner's work queue is just a query (postings with no position,
  positions with status `new`), not infrastructure. A processing queue for automation comes later,
  Postgres-backed (`SKIP LOCKED`; the owner's separate `pg-job-queue` project may fit). No broker.
- **UI**: server-rendered FastAPI + Jinja + HTMX. The owner reviews Python comfortably but not
  JS/TS, and wants to learn Jinja, so avoid SPAs and keep custom JS minimal.

Data model sketch (nothing below exists yet; build per iteration):

| Step | Data | Manual | Automated later |
|---|---|---|---|
| Dedup | `postings.position_id`; `match_suggestions(posting, candidate_position, score, reason, status)` | Inbox warns "looks like position #12 (reason)", links it; owner attaches or creates a new position | Candidates via `pg_trgm` on normalized company/title + description similarity (agencies change the company) |
| Subfield | `positions.subfield` from a small controlled list | Dropdown | Classifier suggestion |
| Requirements | `skills` + `skill_aliases`; `position_requirements(position, skill, must/nice)` | Add skills | Alias matching on descriptions |
| Decision | `positions.status`: `new → reviewed → apply / reference / skip` | Owner sets it | Match score as a hint |
| Apply | `applications(position, route direct/referral, contact, status, dates)`; `contacts` | Owner fills | n/a |

## Roadmap (see README.md for the public version)

1. ~~**Job posting ingestion**~~: done (`POST /postings` upsert).
2. **Deduplication** (next): `positions`, `postings.position_id`, `match_suggestions`; candidate
   finder that stores a score and a human-readable reason; inbox endpoints (list untriaged
   postings with suggestions, attach to position, create position); minimal Jinja/HTMX triage UI.
3. **Classification**: subfield + requirements on positions, skills/aliases dictionary.
4. **Application tracking**: decision status, applications, contacts (referral route).
5. **Search** and **skill insights / trends**.
6. **Automation**: suggestion producers + background processing queue.
7. Optional: match scoring; resume building from user-provided pieces.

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
