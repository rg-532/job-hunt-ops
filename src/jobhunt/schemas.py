from datetime import datetime
from typing import Annotated, Any

from pydantic import AnyHttpUrl, AwareDatetime, BaseModel, ConfigDict, Field

ShortText = Annotated[str, Field(min_length=1, max_length=256)]


class PostingIn(BaseModel):
    """A posting as submitted by any client. Re-submitting the same `source` + `source_id`
    updates it; fields sent as null keep their stored value."""

    model_config = ConfigDict(extra="forbid")

    source: Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[a-z0-9][a-z0-9_.-]*$")]
    source_id: ShortText
    url: AnyHttpUrl
    title: ShortText
    company: ShortText
    company_url: AnyHttpUrl | None = None
    location: ShortText | None = None
    apply_url: AnyHttpUrl | None = None
    tags: list[ShortText] = Field(default_factory=list, max_length=50)
    description: str = Field(default="", max_length=100_000)
    attributes: dict[str, Any] = Field(default_factory=dict)
    seen_at: AwareDatetime | None = Field(default=None, description="When the posting was seen; default now")


class PostingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    source_id: str
    url: str
    title: str
    company: str
    company_url: str | None
    location: str | None
    apply_url: str | None
    tags: list[str]
    description: str
    attributes: dict[str, Any]
    first_seen_at: datetime
    last_seen_at: datetime
    created_at: datetime
    updated_at: datetime
