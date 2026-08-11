from typing import Literal
from customer_resolution.state import CaseState

# the routing function. This function chooses the next node but does not modify the state.
def route_next_action(state: CaseState) -> Literal["investigate_customer", "send_to_support"]:
    if state["next_action"] == "investigate_customer":
        return "investigate_customer"

    return "send_to_support"

# create a graph node that uses the tool get_customer_record

def route_after_customer_lookup(state: CaseState) -> Literal["investigate_payment", "customer_not_found"]:
    if state["customer_record"] is None:
        return "customer_not_found"

    return "investigate_payment"

def route_after_resolution(state: CaseState) -> Literal["request_human_approval", "complete_without_approval"]:
    if state["requires_approval"]:
        return "request_human_approval"

    return "complete_without_approval"



def route_after_approval(state: CaseState) -> Literal["execute_refund", "close_rejected_case"]:
    if state["approval_status"] == "approved":
        return "execute_refund"

    return "close_rejected_case"