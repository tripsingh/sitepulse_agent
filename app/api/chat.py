"""POST /ai/chat -- general analytics assistant."""

from __future__ import annotations

from fastapi import APIRouter, Request

from app.schemas.common import APIResponse
from app.schemas.requests import ChatRequest
from app.services.analytics_service import get_analytics_service
from app.utils.responses import build_response

router = APIRouter(prefix="/ai", tags=["chat"])


@router.post("/chat", response_model=APIResponse)
async def chat(payload: ChatRequest, request: Request) -> APIResponse:
    service = get_analytics_service()
    result = await service.chat(
        site_id=payload.site_id,
        query=payload.query,
        date_range=payload.range.value,
        conversation_id=payload.conversation_id,
    )
    return build_response(
        data=result["data"],
        message=result["message"] or "Chat response generated",
        site_id=payload.site_id,
        date_range=payload.range.value,
        request_id=request.headers.get("x-request-id"),
        extra={"detected_intent": str(result.get("detected_intent", ""))},
    )
