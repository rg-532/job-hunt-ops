from fastapi import FastAPI

from jobhunt.api import health, postings


def create_app() -> FastAPI:
    app = FastAPI(title="jobhunt", version="0.1.0")
    app.include_router(health.router)
    app.include_router(postings.router)
    return app


app = create_app()
