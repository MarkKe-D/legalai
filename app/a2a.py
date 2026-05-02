"""A2A (Agent-to-Agent) mode entry point.

This server exposes the review agent via A2A protocol,
allowing other agents to invoke the review workflow programmatically.
"""
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.langgraph.review_graph import run_review
from app.core.logging import get_logger, setup_logging

logger = get_logger(__name__)


# ─── A2A Message Schemas ──────────────────────────────────────────────────────

class A2AMessage(BaseModel):
    """Incoming A2A task message."""

    task_id: str | None = None
    action: str  # e.g. "review_document"
    payload: dict[str, Any]
    caller_agent_id: str | None = None


class A2AResponse(BaseModel):
    """A2A task response."""

    task_id: str
    status: str
    result: Any = None
    error: str | None = None


# ─── A2A App ──────────────────────────────────────────────────────────────────

def create_a2a_app() -> FastAPI:
    settings = get_settings()
    setup_logging(debug=settings.debug)

    a2a_app = FastAPI(
        title=f"{settings.app_name} A2A",
        version=settings.app_version,
        description="Agent-to-Agent interface for LegalAI document review",
        docs_url="/docs",
    )

    @a2a_app.get("/health")
    async def health() -> dict:
        return {"status": "ok", "mode": "a2a", "version": settings.app_version}

    @a2a_app.get("/.well-known/agent-card")
    async def agent_card() -> dict:
        """Return agent capability card for A2A discovery."""
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "description": "Legal document review agent",
            "capabilities": ["review_document"],
            "input_schema": {
                "type": "object",
                "properties": {
                    "document_name": {"type": "string"},
                    "document_type": {"type": "string", "enum": ["pdf", "ppt", "pptx", "docx", "doc"]},
                    "document_content": {"type": "string"},
                    "review_type": {"type": "string", "default": "general"},
                },
                "required": ["document_name", "document_type", "document_content"],
            },
        }

    @a2a_app.post("/tasks/send", response_model=A2AResponse)
    async def send_task(message: A2AMessage) -> A2AResponse:
        """Receive an A2A task and execute the requested action."""
        task_id = message.task_id or str(uuid.uuid4())
        logger.info("a2a_task_received", task_id=task_id, action=message.action, caller=message.caller_agent_id)

        if message.action == "review_document":
            payload = message.payload
            try:
                result = await run_review(
                    document_name=payload["document_name"],
                    document_type=payload["document_type"],
                    document_content=payload.get("document_content", ""),
                    review_type=payload.get("review_type", "general"),
                )
                return A2AResponse(task_id=task_id, status="completed", result=result.model_dump())
            except Exception as exc:
                logger.exception("a2a_task_failed", task_id=task_id, error=str(exc))
                return A2AResponse(task_id=task_id, status="failed", error=str(exc))

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown action: {message.action}",
        )

    return a2a_app


a2a_app = create_a2a_app()
