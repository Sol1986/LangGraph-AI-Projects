"""Conditional-edge functions for the resolution graph.

Each function only chooses the next node based on state that has already
been set by an earlier node — none of them modify state themselves.
"""

from typing import Literal

from customer_resolution.state import CaseState


def route_next_action(
    state: CaseState,
) -> Literal["investigate_customer", "send_to_support"]:
    """Send billing cases into the investigation path, everything else to support."""
    if state["next_action"] == "investigate_customer":
        return "investigate_customer"

    return "send_to_support"


def route_after_customer_lookup(
    state: CaseState,
) -> Literal["investigate_payment", "customer_not_found"]:
    """Stop the billing path early if no customer record could be found."""
    if state["customer_record"] is None:
        return "customer_not_found"

    return "investigate_payment"


def route_after_resolution(
    state: CaseState,
) -> Literal["request_human_approval", "complete_without_approval"]:
    """Gate high-value refunds behind human approval; let small ones through."""
    if state["requires_approval"]:
        return "request_human_approval"

    return "complete_without_approval"


def route_after_approval(
    state: CaseState,
) -> Literal["execute_refund", "close_rejected_case"]:
    """Only proceed to execute the refund if a human approved it."""
    if state["approval_status"] == "approved":
        return "execute_refund"

    return "close_rejected_case"
