"""Builds and compiles the LangGraph state machine for customer case resolution."""

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from customer_resolution.nodes import (
    choose_next_action,
    close_rejected_case,
    complete_without_approval,
    customer_not_found,
    execute_refund,
    investigate_customer,
    investigate_payment,
    propose_resolution,
    request_human_approval,
    send_to_support,
    triage_case,
)
from customer_resolution.routing import (
    route_after_approval,
    route_after_customer_lookup,
    route_after_resolution,
    route_next_action,
)
from customer_resolution.state import CaseState


def build_graph() -> CompiledStateGraph:
    """Wire up every node and routing edge into a compiled, checkpointed graph.

    Uses an in-memory checkpointer so the graph can pause mid-run at
    request_human_approval and later resume from that exact point once a
    human decision arrives via Command(resume=...).
    """
    builder = StateGraph(CaseState)

    builder.add_node("triage_case", triage_case)
    builder.add_node("choose_next_action", choose_next_action)
    builder.add_node("investigate_payment", investigate_payment)
    builder.add_node("send_to_support", send_to_support)
    builder.add_node("investigate_customer", investigate_customer)
    builder.add_node("customer_not_found", customer_not_found)
    builder.add_node("propose_resolution", propose_resolution)
    builder.add_node("request_human_approval", request_human_approval)
    builder.add_node("complete_without_approval", complete_without_approval)
    builder.add_node("execute_refund", execute_refund)
    builder.add_node("close_rejected_case", close_rejected_case)

    builder.add_edge(START, "triage_case")
    builder.add_edge("triage_case", "choose_next_action")

    builder.add_conditional_edges("choose_next_action", route_next_action)

    builder.add_conditional_edges("investigate_customer", route_after_customer_lookup)
    builder.add_edge("investigate_payment", "propose_resolution")
    builder.add_conditional_edges("propose_resolution", route_after_resolution)
    builder.add_conditional_edges("request_human_approval", route_after_approval)
    builder.add_edge("complete_without_approval", "execute_refund")
    builder.add_edge("execute_refund", END)
    builder.add_edge("close_rejected_case", END)

    builder.add_edge("send_to_support", END)
    builder.add_edge("customer_not_found", END)

    checkpointer = InMemorySaver()

    return builder.compile(checkpointer=checkpointer)


graph = build_graph()
