"""Typed shape of the LangGraph state shared across every node in the graph."""

from typing import TypedDict


class CustomerRecord(TypedDict):
    """Account details returned by the (simulated) customer lookup tool."""

    name: str
    plan: str
    account_status: str


class BillingRecord(TypedDict):
    """Payment evidence returned by the (simulated) billing lookup tool."""

    payment_id: str
    amount: float
    currency: str
    duplicate_charge: bool


class CaseState(TypedDict):
    """The state LangGraph threads through every node in the resolution graph.

    Each node returns only the keys it updates; LangGraph merges the return
    value into this shared state as the case moves through the graph.
    """

    customer_message: str
    # Set by triage_case. LangGraph's default merge behavior replaces this
    # key with the node's return value (e.g. "billing"), which is exactly
    # what we want here.
    category: str
    next_action: str
    case_result: str
    customer_id: str
    customer_record: CustomerRecord | None
    billing_record: BillingRecord | None
    recommended_action: str
    refund_amount: float
    requires_approval: bool  # the system's policy decision, not the LLM's.
    # What happened during human review: pending / approved / rejected / not_required.
    approval_status: str
    refund_status: str  # whether the refund action actually happened.
    refund_id: str
    resolution_reason: str


def create_case_state(customer_id: str, customer_message: str) -> CaseState:
    """Build a fresh CaseState with safe defaults before the graph runs.

    Every field a node might read before it has been set needs an explicit
    default here so nodes never have to guard against missing keys.
    """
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
