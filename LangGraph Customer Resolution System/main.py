from langgraph.types import Command # supplies the human decision when we resume the graph, pauses a node and asks for external input.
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