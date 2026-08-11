from typing import Literal
from pydantic import BaseModel

# the only output shape the triage node may produce.
class TriageDecision(BaseModel): # BaseModel turns the class into a validated structured-output schema.
    category: Literal["billing", "general"] # Literal prevents the model from inventing categories like "payments" or "account_issue".


class ResolutionDecision(BaseModel):
    recommended_action: Literal[
        "refund_duplicate_charge",
        "no_refund",
        "manual_billing_review",
    ]
    explanation: str