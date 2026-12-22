# job-hunt-ops
Provides tools to analyze job listings, manage contacts for referrals and more!

## Goals

The project is built iteratively, one feature at a time.

- **Job posting ingestion** – store job postings and referral contacts through a simple API.
- **Deduplication** – merge raw postings into unique job listings, catching reposts, agency
  re-posts of the same role, and lightly rephrased descriptions.
- **Skill insights** – maintain a dictionary of skills and their aliases, detect them in job
  descriptions, and see which skills are in demand right now.
- **Search** – find jobs by company, position type and more.
- **Resume builder** *(optional)* – assemble a tailored resume from pieces you provide, based on
  the skills a job asks for.
- **Match scoring** *(optional)* – score how well your profile fits a job.
- **Application tracking** *(optional)* – track application status and the contacts involved.

Alongside the features, the project is a playground for backend infrastructure, CI/CD and
DevOps practices.

## Stack

Python 3.14 · FastAPI · SQLAlchemy 2 · PostgreSQL 18 · Alembic · Docker Compose · uv · pytest +
Testcontainers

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
