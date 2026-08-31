"""Gradio demo UI for the customer resolution graph.

Wraps graph.invoke() with a small session dict so the browser can resume a
paused (human-approval-pending) case across separate button clicks, since
each click is a fresh call into these functions.
"""

from typing import Any
from uuid import uuid4

import gradio as gr
from langgraph.types import Command
from PIL import Image as PILImage
from PIL import ImageDraw, ImageFont

from customer_resolution.graph import graph
from customer_resolution.state import create_case_state


def make_config(thread_id: str) -> dict[str, dict[str, str]]:
    """Build the LangGraph config that scopes a run to one checkpointed thread."""
    return {
        "configurable": {
            "thread_id": thread_id,
        }
    }


def prepare_output(result: dict[str, Any]) -> dict[str, Any]:
    """Convert LangGraph's result into JSON-safe data for Gradio."""

    output = {key: value for key, value in result.items() if key != "__interrupt__"}

    interrupts = result.get("__interrupt__")

    if interrupts:
        output["approval_request"] = interrupts[0].value

    return output


def format_status(result: dict[str, Any]) -> str:
    """Render the graph result as a short Markdown status line for the UI."""
    if "__interrupt__" in result:
        approval = result["__interrupt__"][0].value

        return (
            "## Human approval required\n\n"
            f"Customer: `{approval['customer_id']}`  \n"
            f"Refund: **${approval['refund_amount']:.2f} "
            f"{approval['currency']}**"
        )

    refund_status = result.get("refund_status", "completed")
    case_result = result.get("case_result", "Case completed.")

    return f"## Status: {str(refund_status).replace('_', ' ').title()}\n\n{case_result}"


def make_flow_diagram(result: dict[str, Any]) -> PILImage.Image:
    """Render only the LangGraph path followed by the current case."""

    nodes: list[tuple[str, str]] = [
        ("request", "Customer Request"),
        ("triage", "Triage Case"),
        ("route", "Choose Next Action"),
    ]
    edges: list[tuple[str, str]] = [
        ("request", "triage"),
        ("triage", "route"),
    ]

    # Reconstruct which branch the graph actually took from the result data,
    # since the diagram should only show the path this case followed.
    if result.get("category") != "billing":
        nodes.extend(
            [
                ("support", "Send to Support"),
                ("end", "Case Closed"),
            ]
        )
        edges.extend(
            [
                ("route", "support"),
                ("support", "end"),
            ]
        )
        final_node = "end"
        final_class = "completed"
    else:
        nodes.append(("customer", "Investigate Customer"))
        edges.append(("route", "customer"))

        if result.get("customer_record") is None:
            nodes.extend(
                [
                    ("not_found", "Customer Not Found"),
                    ("end", "Safe Stop"),
                ]
            )
            edges.extend(
                [
                    ("customer", "not_found"),
                    ("not_found", "end"),
                ]
            )
            final_node = "end"
            final_class = "stopped"
        else:
            nodes.extend(
                [
                    ("payment", "Investigate Payment"),
                    ("resolution", "Propose Resolution"),
                ]
            )
            edges.extend(
                [
                    ("customer", "payment"),
                    ("payment", "resolution"),
                ]
            )

            if "__interrupt__" in result:
                nodes.append(("approval", "Human Approval Pending"))
                edges.append(("resolution", "approval"))
                final_node = "approval"
                final_class = "pending"
            elif result.get("approval_status") == "approved":
                nodes.extend(
                    [
                        ("approval", "Human Approved"),
                        ("refund", "Execute Refund"),
                        ("end", "Refund Completed"),
                    ]
                )
                edges.extend(
                    [
                        ("resolution", "approval"),
                        ("approval", "refund"),
                        ("refund", "end"),
                    ]
                )
                final_node = "end"
                final_class = "completed"
            elif result.get("approval_status") == "rejected":
                nodes.extend(
                    [
                        ("approval", "Human Rejected"),
                        ("rejected", "Close Rejected Case"),
                        ("end", "No Refund Executed"),
                    ]
                )
                edges.extend(
                    [
                        ("resolution", "approval"),
                        ("approval", "rejected"),
                        ("rejected", "end"),
                    ]
                )
                final_node = "end"
                final_class = "stopped"
            else:
                nodes.extend(
                    [
                        ("automatic", "Approval Not Required"),
                        ("refund", "Execute Refund"),
                        ("end", "Refund Completed"),
                    ]
                )
                edges.extend(
                    [
                        ("resolution", "automatic"),
                        ("automatic", "refund"),
                        ("refund", "end"),
                    ]
                )
                final_node = "end"
                final_class = "completed"

    canvas_width = 900
    box_width = 430
    box_height = 64
    vertical_gap = 42
    margin = 40
    canvas_height = (
        margin * 2 + len(nodes) * box_height + (len(nodes) - 1) * vertical_gap
    )

    image = PILImage.new(
        "RGB",
        (canvas_width, canvas_height),
        color="#f8fafc",
    )
    draw = ImageDraw.Draw(image)

    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except OSError:
        font = ImageFont.load_default()

    final_colors = {
        "completed": ("#dcfce7", "#15803d", "#14532d"),
        "pending": ("#fef3c7", "#d97706", "#78350f"),
        "stopped": ("#fee2e2", "#dc2626", "#7f1d1d"),
    }

    left = (canvas_width - box_width) // 2

    for index, (node_id, label) in enumerate(nodes):
        top = margin + index * (box_height + vertical_gap)
        right = left + box_width
        bottom = top + box_height

        if node_id == final_node:
            fill, outline, text_color = final_colors[final_class]
        else:
            fill, outline, text_color = "#dbeafe", "#2563eb", "#1e3a8a"

        draw.rounded_rectangle(
            (left, top, right, bottom),
            radius=14,
            fill=fill,
            outline=outline,
            width=3,
        )

        text_box = draw.textbbox((0, 0), label, font=font)
        text_width = text_box[2] - text_box[0]
        text_height = text_box[3] - text_box[1]
        text_x = left + (box_width - text_width) / 2
        text_y = top + (box_height - text_height) / 2 - 2
        draw.text(
            (text_x, text_y),
            label,
            fill=text_color,
            font=font,
        )

        if index < len(nodes) - 1:
            arrow_x = canvas_width // 2
            arrow_start = bottom
            arrow_end = bottom + vertical_gap - 8
            draw.line(
                (arrow_x, arrow_start, arrow_x, arrow_end),
                fill="#64748b",
                width=4,
            )
            draw.polygon(
                [
                    (arrow_x - 8, arrow_end - 8),
                    (arrow_x + 8, arrow_end - 8),
                    (arrow_x, arrow_end + 2),
                ],
                fill="#64748b",
            )

    return image


def run_case(
    customer_id: str,
    customer_message: str,
) -> tuple[dict[str, Any], dict[str, Any], str, PILImage.Image]:
    """Start a new case: invoke the graph and return everything the UI needs.

    Returns (session, state_output, status_output, flow_diagram) matching
    the outputs wired to the "Run Customer Case" button.
    """
    if not customer_message.strip():
        raise gr.Error("Enter a customer message.")

    thread_id = f"case-{uuid4()}"

    initial_state = create_case_state(
        customer_id=customer_id,
        customer_message=customer_message,
    )

    result = graph.invoke(
        initial_state,
        config=make_config(thread_id),
    )

    session = {
        "thread_id": thread_id,
        "pending_approval": "__interrupt__" in result,
    }

    return (
        session,
        prepare_output(result),
        format_status(result),
        make_flow_diagram(result),
    )


def resume_case(
    session: dict[str, Any] | None,
    approved: bool,
) -> tuple[dict[str, Any], dict[str, Any], str, PILImage.Image]:
    """Resume a paused case with a human's approve/reject decision.

    Looks up the case by the thread_id stored in the session dict from the
    original run_case() call, then resumes the graph via Command(resume=...).
    """
    if not session or not session.get("pending_approval"):
        raise gr.Error("There is no case waiting for approval.")

    thread_id = str(session["thread_id"])

    result = graph.invoke(
        Command(resume=approved),
        config=make_config(thread_id),
    )

    updated_session = {
        "thread_id": thread_id,
        "pending_approval": False,
    }

    return (
        updated_session,
        prepare_output(result),
        format_status(result),
        make_flow_diagram(result),
    )


def approve_case(
    session: dict[str, Any] | None,
) -> tuple[dict[str, Any], dict[str, Any], str, PILImage.Image]:
    """Handler for the "Approve Refund" button."""
    return resume_case(session, approved=True)


def reject_case(
    session: dict[str, Any] | None,
) -> tuple[dict[str, Any], dict[str, Any], str, PILImage.Image]:
    """Handler for the "Reject Refund" button."""
    return resume_case(session, approved=False)


with gr.Blocks(title="AI Customer Resolution System") as demo:
    session_state = gr.State(value=None)

    gr.Markdown(
        """
        # AI Customer Resolution System

        A LangGraph workflow that investigates customer and billing
        information, recommends a resolution, and pauses high-value
        refunds for human approval.
        """
    )

    with gr.Row():
        with gr.Column():
            customer_id = gr.Radio(
                choices=["cus_001", "cus_002", "cus_999"],
                value="cus_002",
                label="Demo customer",
            )

            gr.Markdown(
                """
                - `cus_001`: $29 automatic refund
                - `cus_002`: $899 human approval required
                - `cus_999`: unknown customer safety path
                """
            )

            customer_message = gr.Textbox(
                value="I was charged twice for my subscription.",
                label="Customer message",
                lines=4,
            )

            run_button = gr.Button(
                "Run Customer Case",
                variant="primary",
            )

            with gr.Row():
                approve_button = gr.Button(
                    "Approve Refund",
                    variant="primary",
                )
                reject_button = gr.Button(
                    "Reject Refund",
                    variant="stop",
                )

        with gr.Column():
            status_output = gr.Markdown("## Ready")

            state_output = gr.JSON(
                label="LangGraph state",
            )

    gr.Markdown("## Executed LangGraph Path")
    flow_output = gr.Image(
        label="Path followed by this customer case",
        type="pil",
        interactive=False,
    )

    run_button.click(
        fn=run_case,
        inputs=[customer_id, customer_message],
        outputs=[session_state, state_output, status_output, flow_output],
    )

    approve_button.click(
        fn=approve_case,
        inputs=[session_state],
        outputs=[session_state, state_output, status_output, flow_output],
    )

    reject_button.click(
        fn=reject_case,
        inputs=[session_state],
        outputs=[session_state, state_output, status_output, flow_output],
    )


if __name__ == "__main__":
    demo.launch()
