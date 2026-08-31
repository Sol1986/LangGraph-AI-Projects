"""Renders the compiled graph's structure to a PNG for docs/demo purposes."""

from pathlib import Path

from customer_resolution.graph import graph

output_path = Path("customer_resolution_graph.png")

png_data = graph.get_graph().draw_mermaid_png()
output_path.write_bytes(png_data)

print(f"Graph saved to: {output_path.resolve()}")
