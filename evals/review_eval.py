"""Basic evaluation harness for the review agent."""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class EvalCase:
    """A single evaluation case."""

    name: str
    document_content: str
    document_type: str = "pdf"
    review_type: str = "general"
    expected_issues_min: int = 0
    expected_risk_max: float = 10.0
    metadata: dict[str, Any] = field(default_factory=dict)


# Sample eval dataset
EVAL_DATASET: list[EvalCase] = [
    EvalCase(
        name="clean_contract",
        document_content="Standard NDA agreement with clear terms.",
        expected_issues_min=0,
        expected_risk_max=5.0,
    ),
    EvalCase(
        name="risky_clause",
        document_content="Unlimited liability clause without any cap.",
        review_type="compliance",
        expected_issues_min=1,
    ),
]


async def run_evals() -> list[dict[str, Any]]:
    """Run all eval cases and return results."""
    from app.model.review_graph import run_review

    results = []
    for case in EVAL_DATASET:
        result = await run_review(
            document_name=f"{case.name}.{case.document_type}",
            document_type=case.document_type,
            document_content=case.document_content,
            review_type=case.review_type,
        )
        passed = (
            len(result.issues) >= case.expected_issues_min
            and (result.risk_score or 0.0) <= case.expected_risk_max
        )
        results.append(
            {
                "case": case.name,
                "passed": passed,
                "issues_count": len(result.issues),
                "risk_score": result.risk_score,
            }
        )
    return results


if __name__ == "__main__":
    import asyncio

    results = asyncio.run(run_evals())
    for r in results:
        status = "✅" if r["passed"] else "❌"
        print(f"{status} {r['case']}: issues={r['issues_count']}, risk={r['risk_score']}")
