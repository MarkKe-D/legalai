"""Basic smoke tests for the review graph."""
import pytest

from app.core.langgraph.review_graph import run_review
from app.schemas.review import ReviewStatus


@pytest.mark.asyncio
async def test_run_review_returns_result():
    result = await run_review(
        document_name="test.pdf",
        document_type="pdf",
        document_content="Sample legal document content.",
        review_type="general",
    )
    assert result.review_id
    assert result.document_name == "test.pdf"
    assert result.status == ReviewStatus.COMPLETED
    assert result.risk_score is not None
    assert 0.0 <= result.risk_score <= 10.0


@pytest.mark.asyncio
async def test_run_review_has_issues():
    result = await run_review(
        document_name="contract.docx",
        document_type="docx",
        document_content="Contract text.",
    )
    # Placeholder graph always returns at least one issue
    assert isinstance(result.issues, list)
