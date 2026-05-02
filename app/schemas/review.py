"""AI interaction schemas — data types used inside the LangGraph workflow.

These types describe:
- LangGraph state flowing between nodes
- Structured outputs from the LLM (tool calls, parsed results)
- Internal domain objects (ReviewIssue, ReviewResult)
"""
from enum import Enum
from typing import Annotated, Any

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


# ─── Enums ────────────────────────────────────────────────────────────────────

class DocumentType(str, Enum):
    PDF = "pdf"
    PPT = "ppt"
    PPTX = "pptx"
    DOCX = "docx"
    DOC = "doc"


class ReviewStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ReviewSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ─── Domain Objects ───────────────────────────────────────────────────────────

class ReviewIssue(BaseModel):
    """A single issue discovered during document review."""

    issue_id: str = Field(description="Unique identifier for this issue")
    severity: ReviewSeverity
    category: str = Field(description="Issue category, e.g. 'compliance', 'risk', 'formatting'")
    title: str = Field(description="Short title of the issue")
    description: str = Field(description="Detailed description of the issue")
    location: str | None = Field(default=None, description="Location in the document (page, slide, section)")
    recommendation: str | None = Field(default=None, description="Suggested action to resolve the issue")


class ReviewResult(BaseModel):
    """Final structured output produced by the review workflow."""

    review_id: str
    document_name: str
    status: ReviewStatus
    summary: str | None = None
    issues: list[ReviewIssue] = Field(default_factory=list)
    risk_score: float | None = Field(default=None, ge=0.0, le=10.0)
    metadata: dict[str, Any] = Field(default_factory=dict)


# ─── LangGraph State ──────────────────────────────────────────────────────────

class ReviewState(TypedDict):
    """State that flows between nodes in the review graph.

    All graph nodes read from and write to this state.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    document_name: str
    document_type: str
    document_content: str
    review_type: str
    review_id: str
    issues: list[dict[str, Any]]
    summary: str
    risk_score: float
    status: str
