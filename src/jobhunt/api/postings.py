from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, literal_column, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from jobhunt.db import get_session
from jobhunt.models import Posting
from jobhunt.schemas import PostingIn, PostingOut

router = APIRouter(prefix="/postings", tags=["postings"])
SessionDep = Annotated[Session, Depends(get_session)]

# On re-submit, a null keeps the stored value instead of erasing it.
_KEEP_IF_NULL = ("company_url", "location", "apply_url")


@router.post(
    "",
    response_model=PostingOut,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "Existing posting updated", "model": PostingOut}},
)
def upsert_posting(body: PostingIn, response: Response, session: SessionDep) -> Posting:
    """Create a posting, or update the one with the same `source` + `source_id`."""
    seen_at = body.seen_at or datetime.now(UTC)
    values = body.model_dump(mode="json", exclude={"seen_at"})

    stmt = insert(Posting).values(**values, first_seen_at=seen_at, last_seen_at=seen_at)
    new = stmt.excluded
    updates = {
        "url": new.url,
        "title": new.title,
        "company": new.company,
        "tags": new.tags,
        **{col: func.coalesce(new[col], Posting.__table__.c[col]) for col in _KEEP_IF_NULL},
        "description": func.coalesce(func.nullif(new.description, ""), Posting.description),
        "attributes": Posting.attributes.op("||")(new.attributes),  # shallow merge
        "first_seen_at": func.least(Posting.first_seen_at, new.first_seen_at),
        "last_seen_at": func.greatest(Posting.last_seen_at, new.last_seen_at),
        "updated_at": func.now(),
    }
    stmt = stmt.on_conflict_do_update(index_elements=["source", "source_id"], set_=updates).returning(
        Posting.id,
        literal_column("xmax = 0").label("inserted"),  # Postgres idiom: true when the row was inserted
    )
    posting_id, inserted = session.execute(stmt).one()
    session.commit()

    if not inserted:
        response.status_code = status.HTTP_200_OK
    return session.get_one(Posting, posting_id)


@router.get("", response_model=list[PostingOut])
def list_postings(
    session: SessionDep,
    source: str | None = None,
    company: Annotated[str | None, Query(description="Case-insensitive substring")] = None,
    q: Annotated[str | None, Query(description="Case-insensitive substring of the title")] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Posting]:
    stmt = select(Posting).order_by(Posting.last_seen_at.desc(), Posting.id.desc())
    if source:
        stmt = stmt.where(Posting.source == source)
    if company:
        stmt = stmt.where(Posting.company.icontains(company, autoescape=True))
    if q:
        stmt = stmt.where(Posting.title.icontains(q, autoescape=True))
    return list(session.scalars(stmt.limit(limit).offset(offset)))


@router.get("/{posting_id}", response_model=PostingOut)
def get_posting(posting_id: int, session: SessionDep) -> Posting:
    posting = session.get(Posting, posting_id)
    if posting is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Posting not found")
    return posting
