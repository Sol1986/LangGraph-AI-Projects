"""Runs a single customer case through the graph from the command line.

Demonstrates the human-in-the-loop approval flow: if the graph pauses on a
high-value refund, this script prompts for a yes/no decision and resumes
the graph with it via Command(resume=...).
"""

from langgraph.types import Command

from customer_resolution.graph import graph
from customer_resolution.state import create_case_state

# The thread_id tells the checkpointer which saved case state belongs to this run.
config = {"configurable": {"thread_id": "case-001"}}

initial_state = create_case_state(
    customer_id="cus_002",
    customer_message="I was charged twice for my enterprise subscription.",
)

result = graph.invoke(
    initial_state,
    config=config,
)

print("Initial result:")
print(result)

if "__interrupt__" in result:
    approval_request = result["__interrupt__"][0].value
    print("\nHuman approval required:")
    print(approval_request)

    answer = input("\nApprove refund? Type yes or no: ")
    approved = answer.strip().lower() == "yes"

    resumed_result = graph.invoke(
        Command(resume=approved),
        config=config,
    )

    print("\nResumed result:")
    print(resumed_result)
else:
    print("\nThe graph completed without human approval.")
