"""Structured-output schemas that constrain what the LLM is allowed to return.

Passing these as text_format keeps each LLM call to a fixed, validated
shape instead of free-form text the rest of the graph would have to parse
and could get wrong.
"""

from typing import Literal

from pydantic import BaseModel


class TriageDecision(BaseModel):
    """The only output shape triage_case may produce."""

    # Literal prevents the model from inventing categories like "payments"
    # or "account_issue".
    category: Literal["billing", "general"]


class ResolutionDecision(BaseModel):
    """The only output shape get_llm_resolution_decision may produce."""

    recommended_action: Literal[
        "refund_duplicate_charge",
        "no_refund",
        "manual_billing_review",
    ]
    explanation: str
