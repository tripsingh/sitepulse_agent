"""Shared response envelope used by every API endpoint."""

from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ResponseMetadata(BaseModel):
    """Optional metadata attached to a response."""

    request_id: Optional[str] = None
    site_id: Optional[str] = None
    range: Optional[str] = None
    generated_at: Optional[str] = None
    extra: Optional[dict] = None


class APIResponse(BaseModel, Generic[T]):
    """
    Standard envelope returned by every endpoint:

    {
        "success": true,
        "message": "...",
        "data": {},
        "metadata": {}
    }
    """

    success: bool = True
    message: str = "OK"
    data: Optional[T] = None
    metadata: Optional[ResponseMetadata] = Field(default_factory=ResponseMetadata)
