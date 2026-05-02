"""LangGraph document review agent/workflow."""
import uuid
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, START, StateGraph

from app.core.logging import get_logger
from app.core.prompts.review_prompts import review_prompt, risk_scoring_prompt
from app.schemas.review import (
    ReviewIssue,
    ReviewResult,
    ReviewSeverity,
    ReviewState,
    ReviewStatus,
)

logger = get_logger(__name__)


# ─── Nodes ─────────────────────────────────────────────────────────────────────

async def extract_content(state: ReviewState, config: RunnableConfig) -> dict[str, Any]:
    """Extract and preprocess document content before analysis."""
    logger.info("extracting_content", document=state["document_name"])
    # TODO: Implement real document parsing (PyMuPDF for PDF, python-pptx for PPT, etc.)
    return {
        "messages": [HumanMessage(content=f"Review document: {state['document_name']}")],
        "status": ReviewStatus.PROCESSING.value,
    }


async def analyze_document(state: ReviewState, config: RunnableConfig) -> dict[str, Any]:
    """Run LLM-based analysis on the document content."""
    logger.info("analyzing_document", document=state["document_name"], review_type=state["review_type"])

    # TODO: Uncomment and configure when OPENAI_API_KEY is set
    # from app.core.config import get_settings
    # from langchain_openai import ChatOpenAI
    # settings = get_settings()
    # llm = ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key)
    # chain = review_prompt | llm
    # response = await chain.ainvoke({
    #     "review_type": state["review_type"],
    #     "document_name": state["document_name"],
    #     "document_type": state["document_type"],
    #     "document_content": state["document_content"],
    # })

    placeholder_issues = [
        {
            "issue_id": str(uuid.uuid4()),
            "severity": ReviewSeverity.LOW.value,
            "category": "placeholder",
            "title": "LLM analysis pending",
            "description": "Real analysis requires OPENAI_API_KEY to be configured.",
            "location": None,
            "recommendation": "Set OPENAI_API_KEY in .env and enable the LLM chain in analyze_document.",
        }
    ]

    return {
        "messages": [AIMessage(content="Document analysis complete (placeholder).")],
        "issues": placeholder_issues,
        "summary": "Placeholder review summary — configure LLM to enable real analysis.",
    }


async def score_risk(state: ReviewState, config: RunnableConfig) -> dict[str, Any]:
    """Calculate an overall risk score based on discovered issues."""
    logger.info("scoring_risk", document=state["document_name"])

    # TODO: Replace with LLM-based scoring using risk_scoring_prompt
    issues = state.get("issues", [])
    severity_weights = {
        ReviewSeverity.LOW.value: 1,
        ReviewSeverity.MEDIUM.value: 3,
        ReviewSeverity.HIGH.value: 6,
        ReviewSeverity.CRITICAL.value: 10,
    }
    total = sum(severity_weights.get(i.get("severity", "low"), 1) for i in issues)
    risk_score = min(total / max(len(issues), 1), 10.0) if issues else 0.0

    return {"risk_score": round(risk_score, 2), "status": ReviewStatus.COMPLETED.value}


# ─── Graph builder ─────────────────────────────────────────────────────────────

def build_review_graph() -> StateGraph:
    """Construct and compile the document review graph."""
    graph = StateGraph(ReviewState)

    graph.add_node("extract_content", extract_content)
    graph.add_node("analyze_document", analyze_document)
    graph.add_node("score_risk", score_risk)

    graph.add_edge(START, "extract_content")
    graph.add_edge("extract_content", "analyze_document")
    graph.add_edge("analyze_document", "score_risk")
    graph.add_edge("score_risk", END)

    return graph.compile()


# Singleton compiled graph
review_graph = build_review_graph()


# ─── Public API ────────────────────────────────────────────────────────────────

async def run_review(
    document_name: str,
    document_type: str,
    document_content: str,
    review_type: str = "general",
) -> ReviewResult:
    """Run the document review workflow and return a structured result."""
    review_id = str(uuid.uuid4())
    initial_state: ReviewState = {
        "messages": [],
        "document_name": document_name,
        "document_type": document_type,
        "document_content": document_content,
        "review_type": review_type,
        "review_id": review_id,
        "issues": [],
        "summary": "",
        "risk_score": 0.0,
        "status": ReviewStatus.PENDING.value,
    }

    final_state = await review_graph.ainvoke(initial_state)

    issues = [ReviewIssue(**i) for i in final_state.get("issues", [])]
    return ReviewResult(
        review_id=review_id,
        document_name=document_name,
        status=ReviewStatus(final_state.get("status", ReviewStatus.COMPLETED.value)),
        summary=final_state.get("summary"),
        issues=issues,
        risk_score=final_state.get("risk_score"),
    )
