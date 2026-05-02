"""Prompt templates for the document review workflow."""
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate

# ─── System Prompts ───────────────────────────────────────────────────────────

REVIEW_SYSTEM_PROMPT = """\
You are an expert legal document reviewer. Your task is to analyze the provided \
document and identify issues related to:

1. **Compliance** — violations of regulatory requirements or legal standards
2. **Risk** — clauses or language that may expose parties to legal risk
3. **Clarity** — ambiguous or contradictory terms
4. **Completeness** — missing essential clauses or information

For each issue found, provide:
- A clear title
- The severity level (low / medium / high / critical)
- The exact location in the document (page, section, slide number)
- A detailed description of the problem
- A concrete recommendation for resolution

Focus on issues relevant to a {review_type} review.
Be precise, structured, and actionable in your analysis.
"""

RISK_SCORING_SYSTEM_PROMPT = """\
You are a legal risk assessment expert. Based on the issues identified in the document \
review, compute an overall risk score from 0.0 (no risk) to 10.0 (extreme risk).

Consider:
- Number and distribution of severity levels
- Regulatory exposure
- Financial or reputational consequences

Return a single float value between 0.0 and 10.0, and a one-paragraph executive summary.
"""

# ─── Chat Prompt Templates ────────────────────────────────────────────────────

review_prompt = ChatPromptTemplate.from_messages(
    [
        SystemMessagePromptTemplate.from_template(REVIEW_SYSTEM_PROMPT),
        ("human", "Document name: {document_name}\nDocument type: {document_type}\n\n{document_content}"),
    ]
)

risk_scoring_prompt = ChatPromptTemplate.from_messages(
    [
        SystemMessagePromptTemplate.from_template(RISK_SCORING_SYSTEM_PROMPT),
        ("human", "Issues identified:\n{issues_summary}\n\nProvide the risk score and executive summary."),
    ]
)
