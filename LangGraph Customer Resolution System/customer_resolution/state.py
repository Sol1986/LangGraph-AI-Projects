from typing import TypedDict

# we’ll give the customer-investigation part a realistic data shape.
class CustomerRecord(TypedDict):
    name: str
    plan: str
    account_status: str


class BillingRecord(TypedDict):
    payment_id: str
    amount: float
    currency: str
    duplicate_charge: bool

class CaseState(TypedDict):
    customer_message: str
    category: str # LangGraph uses its default behavior and replaces category with for example, "billing". That is exactly what we want.
    next_action: str
    case_result: str
    customer_id: str
    customer_record: CustomerRecord | None
    billing_record: BillingRecord | None
    recommended_action: str
    refund_amount: float
    requires_approval: bool # is the system’s policy decision.
    approval_status: str # approval_status records what happened in the human-review process.
    refund_status: str # records whether the action actually happened.
    refund_id: str
    resolution_reason: str


def create_case_state(customer_id: str, customer_message: str) -> CaseState:
    return {
        "customer_id": customer_id,
        "customer_message": customer_message,
        "customer_record": None,
        "billing_record": None,
        "category": "",
        "next_action": "",
        "case_result": "",
        "recommended_action": "",
        "refund_amount": 0.00,
        "requires_approval": False,
        "approval_status": "pending",
        "refund_status": "not_started",
        "refund_id": "",
        "resolution_reason": "",
    }


