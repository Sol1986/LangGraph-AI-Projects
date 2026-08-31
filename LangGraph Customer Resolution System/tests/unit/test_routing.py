from customer_resolution.routing import (
    route_after_approval,
    route_after_customer_lookup,
    route_after_resolution,
    route_next_action,
)
from customer_resolution.state import create_case_state


def test_route_next_action_billing():
    state = create_case_state(customer_id="cus_001", customer_message="msg")
    state["next_action"] = "investigate_customer"

    assert route_next_action(state) == "investigate_customer"


def test_route_next_action_general():
    state = create_case_state(customer_id="cus_001", customer_message="msg")
    state["next_action"] = "send_to_support"

    assert route_next_action(state) == "send_to_support"


def test_route_after_customer_lookup_found():
    state = create_case_state(customer_id="cus_001", customer_message="msg")
    state["customer_record"] = {
        "name": "Ada Lovelace",
        "plan": "starter",
        "account_status": "active",
    }

    assert route_after_customer_lookup(state) == "investigate_payment"


def test_route_after_customer_lookup_not_found():
    state = create_case_state(customer_id="cus_999", customer_message="msg")
    state["customer_record"] = None

    assert route_after_customer_lookup(state) == "customer_not_found"


def test_route_after_resolution_requires_approval():
    state = create_case_state(customer_id="cus_001", customer_message="msg")
    state["requires_approval"] = True

    assert route_after_resolution(state) == "request_human_approval"


def test_route_after_resolution_no_approval_needed():
    state = create_case_state(customer_id="cus_001", customer_message="msg")
    state["requires_approval"] = False

    assert route_after_resolution(state) == "complete_without_approval"


def test_route_after_approval_approved():
    state = create_case_state(customer_id="cus_001", customer_message="msg")
    state["approval_status"] = "approved"

    assert route_after_approval(state) == "execute_refund"


def test_route_after_approval_rejected():
    state = create_case_state(customer_id="cus_001", customer_message="msg")
    state["approval_status"] = "rejected"

    assert route_after_approval(state) == "close_rejected_case"
