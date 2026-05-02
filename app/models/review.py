"""API models — data types for HTTP request/response bodies.

These types define the contract between clients and the FastAPI layer.
They are intentionally decoupled from AI-internal schemas.
"""
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.review import DocumentType, ReviewResult


class ReviewRequest(BaseModel):
    """Request body for submitting a document review (text mode)."""

    document_name: str = Field(description="Name of the document being reviewed")
    document_type: DocumentType = Field(description="File type of the document")
    review_type: str = Field(
        default="general",
        description="Review focus: 'general' | 'compliance' | 'risk'",
    )
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Optional metadata to attach to the review",
    )


class ReviewResponse(BaseModel):
    """Standard API response wrapper for review results."""

    success: bool
    data: ReviewResult | None = None
    error: str | None = None
