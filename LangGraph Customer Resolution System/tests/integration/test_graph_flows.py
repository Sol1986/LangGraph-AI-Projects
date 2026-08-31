from uuid import uuid4

from langgraph.types import Command

from customer_resolution.graph import graph
from customer_resolution.state import create_case_state


def _config():
    return {"configurable": {"thread_id": f"test-{uuid4()}"}}


def test_low_value_refund_completes_without_approval(mock_llm):
    mock_llm["category"] = "billing"
    mock_llm["recommended_action"] = "refund_duplicate_charge"

    initial_state = create_case_state(
        customer_id="cus_001",
        customer_message="I was charged twice for my subscription.",
    )

    result = graph.invoke(initial_state, config=_config())

    assert "__interrupt__" not in result
    assert result["requires_approval"] is False
    assert result["refund_status"] == "succeeded"
    assert result["refund_id"] == "refund_demo_pay_001_2900"


def test_high_value_refund_requires_approval_and_can_be_approved(mock_llm):
    mock_llm["category"] = "billing"
    mock_llm["recommended_action"] = "refund_duplicate_charge"

    initial_state = create_case_state(
        customer_id="cus_002",
        customer_message="I was charged twice for my subscription.",
    )
    config = _config()

    result = graph.invoke(initial_state, config=config)

    assert "__interrupt__" in result
    assert result["requires_approval"] is True

    resumed = graph.invoke(Command(resume=True), config=config)

    assert resumed["approval_status"] == "approved"
    assert resumed["refund_status"] == "succeeded"
    assert resumed["refund_id"] == "refund_demo_pay_002_89900"


def test_high_value_refund_can_be_rejected(mock_llm):
    mock_llm["category"] = "billing"
    mock_llm["recommended_action"] = "refund_duplicate_charge"

    initial_state = create_case_state(
        customer_id="cus_002",
        customer_message="I was charged twice for my subscription.",
    )
    config = _config()

    graph.invoke(initial_state, config=config)
    resumed = graph.invoke(Command(resume=False), config=config)

    assert resumed["approval_status"] == "rejected"
    assert resumed["refund_status"] == "not_executed"
    assert resumed["refund_id"] == ""


def test_unknown_customer_short_circuits_before_billing(mock_llm):
    mock_llm["category"] = "billing"

    initial_state = create_case_state(
        customer_id="cus_999",
        customer_message="I was charged twice for my subscription.",
    )

    result = graph.invoke(initial_state, config=_config())

    assert "__interrupt__" not in result
    assert result["customer_record"] is None
    assert result["billing_record"] is None
    assert "cus_999" in result["case_result"]


def test_general_category_routes_to_support_without_billing_lookup(mock_llm):
    mock_llm["category"] = "general"

    initial_state = create_case_state(
        customer_id="cus_001",
        customer_message="How do I reset my password?",
    )

    result = graph.invoke(initial_state, config=_config())

    assert "__interrupt__" not in result
    assert result["billing_record"] is None
    assert result["customer_record"] is None
    assert "How do I reset my password?" in result["case_result"]
