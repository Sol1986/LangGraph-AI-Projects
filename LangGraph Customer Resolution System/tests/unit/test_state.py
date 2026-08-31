from customer_resolution.state import create_case_state


def test_create_case_state_defaults():
    state = create_case_state(customer_id="cus_001", customer_message="hello")

    assert state["customer_id"] == "cus_001"
    assert state["customer_message"] == "hello"
    assert state["customer_record"] is None
    assert state["billing_record"] is None
    assert state["category"] == ""
    assert state["next_action"] == ""
    assert state["case_result"] == ""
    assert state["recommended_action"] == ""
    assert state["refund_amount"] == 0.00
    assert state["requires_approval"] is False
    assert state["approval_status"] == "pending"
    assert state["refund_status"] == "not_started"
    assert state["refund_id"] == ""
    assert state["resolution_reason"] == ""
