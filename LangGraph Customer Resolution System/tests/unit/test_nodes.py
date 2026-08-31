from customer_resolution import nodes
from customer_resolution.llm_schemas import ResolutionDecision
from customer_resolution.state import create_case_state


def make_state(**overrides):
    state = create_case_state(customer_id="cus_001", customer_message="msg")
    state.update(overrides)
    return state


def test_choose_next_action_billing():
    state = make_state(category="billing")

    assert nodes.choose_next_action(state) == {"next_action": "investigate_customer"}


def test_choose_next_action_general():
    state = make_state(category="general")

    assert nodes.choose_next_action(state) == {"next_action": "send_to_support"}


def test_investigate_customer_found():
    state = make_state(customer_id="cus_001")

    result = nodes.investigate_customer(state)

    assert result["customer_record"]["name"] == "Ada Lovelace"


def test_investigate_customer_not_found():
    state = make_state(customer_id="cus_999")

    result = nodes.investigate_customer(state)

    assert result["customer_record"] is None


def test_customer_not_found_message():
    state = make_state(customer_id="cus_999")

    result = nodes.customer_not_found(state)

    assert "cus_999" in result["case_result"]


def test_send_to_support_message():
    state = make_state(customer_message="I need help with my account")

    result = nodes.send_to_support(state)

    assert "I need help with my account" in result["case_result"]


def test_investigate_payment_found():
    state = make_state(customer_id="cus_002")

    result = nodes.investigate_payment(state)

    assert result["billing_record"]["payment_id"] == "pay_002"


def test_investigate_payment_not_found():
    state = make_state(customer_id="cus_999")

    result = nodes.investigate_payment(state)

    assert result["billing_record"] is None


def test_complete_without_approval():
    state = make_state()

    assert nodes.complete_without_approval(state) == {"approval_status": "not_required"}


def test_close_rejected_case_message():
    state = make_state(refund_amount=899.00)

    result = nodes.close_rejected_case(state)

    assert result["refund_status"] == "not_executed"
    assert result["refund_id"] == ""
    assert "$899.00" in result["case_result"]


def test_execute_refund_not_required_when_no_refund_recommended():
    state = make_state(recommended_action="no_refund")

    result = nodes.execute_refund(state)

    assert result == {"refund_status": "not_required", "refund_id": ""}


def test_execute_refund_blocked_when_approval_missing():
    state = make_state(
        recommended_action="refund_duplicate_charge",
        requires_approval=True,
        approval_status="pending",
    )

    result = nodes.execute_refund(state)

    assert result["refund_status"] == "blocked"
    assert result["refund_id"] == ""


def test_execute_refund_blocked_when_billing_record_missing():
    state = make_state(
        recommended_action="refund_duplicate_charge",
        requires_approval=False,
        billing_record=None,
    )

    result = nodes.execute_refund(state)

    assert result["refund_status"] == "blocked"


def test_execute_refund_blocked_when_not_duplicate_charge():
    state = make_state(
        recommended_action="refund_duplicate_charge",
        requires_approval=False,
        billing_record={
            "payment_id": "pay_003",
            "amount": 49.00,
            "currency": "USD",
            "duplicate_charge": False,
        },
    )

    result = nodes.execute_refund(state)

    assert result["refund_status"] == "blocked"


def test_execute_refund_succeeds():
    state = make_state(
        recommended_action="refund_duplicate_charge",
        requires_approval=False,
        refund_amount=29.00,
        billing_record={
            "payment_id": "pay_001",
            "amount": 29.00,
            "currency": "USD",
            "duplicate_charge": True,
        },
    )

    result = nodes.execute_refund(state)

    assert result["refund_status"] == "succeeded"
    assert result["refund_id"] == "refund_demo_pay_001_2900"


def test_execute_refund_succeeds_after_approval():
    state = make_state(
        recommended_action="refund_duplicate_charge",
        requires_approval=True,
        approval_status="approved",
        refund_amount=899.00,
        billing_record={
            "payment_id": "pay_002",
            "amount": 899.00,
            "currency": "USD",
            "duplicate_charge": True,
        },
    )

    result = nodes.execute_refund(state)

    assert result["refund_status"] == "succeeded"
    assert result["refund_id"] == "refund_demo_pay_002_89900"


def test_propose_resolution_blocks_refund_when_evidence_disagrees(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "get_llm_resolution_decision",
        lambda state: ResolutionDecision(
            recommended_action="refund_duplicate_charge",
            explanation="The model thinks this is a duplicate.",
        ),
    )

    state = make_state(
        billing_record={
            "payment_id": "pay_003",
            "amount": 49.00,
            "currency": "USD",
            "duplicate_charge": False,
        }
    )

    result = nodes.propose_resolution(state)

    assert result["recommended_action"] == "manual_billing_review"
    assert result["refund_amount"] == 0.00
    assert result["requires_approval"] is False


def test_propose_resolution_allows_refund_under_approval_limit(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "get_llm_resolution_decision",
        lambda state: ResolutionDecision(
            recommended_action="refund_duplicate_charge",
            explanation="Confirmed duplicate charge.",
        ),
    )

    state = make_state(
        billing_record={
            "payment_id": "pay_001",
            "amount": 29.00,
            "currency": "USD",
            "duplicate_charge": True,
        }
    )

    result = nodes.propose_resolution(state)

    assert result["recommended_action"] == "refund_duplicate_charge"
    assert result["refund_amount"] == 29.00
    assert result["requires_approval"] is False


def test_propose_resolution_requires_approval_above_limit(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "get_llm_resolution_decision",
        lambda state: ResolutionDecision(
            recommended_action="refund_duplicate_charge",
            explanation="Confirmed duplicate charge.",
        ),
    )

    state = make_state(
        billing_record={
            "payment_id": "pay_002",
            "amount": 899.00,
            "currency": "USD",
            "duplicate_charge": True,
        }
    )

    result = nodes.propose_resolution(state)

    assert result["requires_approval"] is True


def test_propose_resolution_passes_through_no_refund(monkeypatch):
    monkeypatch.setattr(
        nodes,
        "get_llm_resolution_decision",
        lambda state: ResolutionDecision(
            recommended_action="no_refund",
            explanation="No duplicate charge found.",
        ),
    )

    state = make_state(
        billing_record={
            "payment_id": "pay_003",
            "amount": 49.00,
            "currency": "USD",
            "duplicate_charge": False,
        }
    )

    result = nodes.propose_resolution(state)

    assert result["recommended_action"] == "no_refund"
    assert result["refund_amount"] == 0.00
    assert result["requires_approval"] is False


def test_get_llm_resolution_decision_returns_manual_review_when_billing_missing():
    state = make_state(billing_record=None)

    decision = nodes.get_llm_resolution_decision(state)

    assert decision.recommended_action == "manual_billing_review"
