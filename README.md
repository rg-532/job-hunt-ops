# job-hunt-ops
Provides tools to analyze job listings, manage contacts for referrals and more!

## How it works

Job hunting means reading the same job several times: it gets reposted, copied by recruitment
agencies, or lightly rephrased. job-hunt-ops turns that stream into a clean, reviewable pipeline:

1. **Collect** job postings as you find them.
2. **Deduplicate** postings into *positions*, the actual jobs behind them. Reposts and agency
   copies attach to an existing position, so each job is reviewed only once.
3. **Classify** each position: its subfield (embedded, backend, DevOps, …) and its requirements,
   the skills and traits it asks for.
4. **Decide**: apply, keep it for reference only (its requirements still count toward skill
   trends), or skip it.
5. **Apply and track**: a direct application or a referral, with the contact involved and the
   application's status.

**Human in the loop.** Every step works manually first, through a review inbox. Automation is
layered on top as *suggestions*, such as "this looks like position #12" or "mentions Kubernetes".
You accept or reject them, so automation never overwrites a decision you made, and how often
suggestions are accepted shows how good they are.

## Goals

The project is built iteratively, one feature at a time.

- **Job posting ingestion** – store job postings through a simple API. *(done)*
- **Deduplication** – group postings into positions, with similar postings flagged for review
  (same company, similar title or description) and a manual attach / new-position decision.
- **Review inbox** – a web UI for triaging new postings and classifying positions.
- **Classification** – subfield tagging and a requirements list per position, backed by a
  dictionary of skills and their aliases.
- **Skill insights** – see which skills are in demand and how that changes over time.
- **Search** – find positions by company, subfield, skill and more.
- **Application tracking** – application status, direct or referral route, and the contacts
  involved.
- **Automation** – pre-fill duplicates, subfields and requirements as suggestions, processed by a
  background job queue.
- **Match scoring** *(optional)* – score how well your profile fits a position.
- **Resume builder** *(optional)* – assemble a tailored resume from pieces you provide, based on
  the skills a position asks for.

Alongside the features, the project is a playground for backend infrastructure, CI/CD and
DevOps practices.

## Stack

Python 3.14 · FastAPI · SQLAlchemy 2 · PostgreSQL 18 · Alembic · Docker Compose · uv · pytest +
Testcontainers

Planned for the web UI: server-rendered Jinja templates with HTMX.

## Running it

Requires Docker and [uv](https://docs.astral.sh/uv/).

```sh
docker compose up -d --build   # Postgres + migrations + API, restarted automatically after reboots
```

- API: <http://localhost:8010> (interactive docs at `/docs`)
- Postgres: `localhost:5433` (user/password/db `jobhunt`)

Ports and credentials can be overridden in `.env` (see `.env.example`). Everything binds to
localhost only.

### API

| Method | Path             | Description                                                        |
|--------|------------------|--------------------------------------------------------------------|
| GET    | `/health`        | API and database status                                            |
| POST   | `/postings`      | Create a posting, or update it if `source` + `source_id` exists    |
| GET    | `/postings`      | List postings (filters: `source`, `company`, `q` on title; paging) |
| GET    | `/postings/{id}` | Get one posting                                                    |

## Development

```sh
uv sync                                  # install dependencies into .venv
uv run pytest                            # tests (start a throwaway Postgres via Docker)
uv run ruff check . && uv run ruff format .
uv run uvicorn jobhunt.main:app --reload --port 8012   # run the API outside Docker
uv run alembic revision --autogenerate -m "..."         # new migration after model changes
```
