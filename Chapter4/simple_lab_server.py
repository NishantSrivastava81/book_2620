"""A minimal MCP-compliant lab server exposing cardiac lab tools over stdio.

Run directly (`python simple_lab_server.py`) or let an MCP client spawn it.
"""

from mcp.server.fastmcp import FastMCP

server = FastMCP("Lab Server")


@server.tool(
    name="get_troponin",  # Tool name as seen by clients
    description="Get troponin lab result for cardiac assessment",  # Tool description
)
def get_troponin(patient_id: str) -> str:
    """Get troponin lab result for cardiac assessment"""
    return f"Patient {patient_id}: Troponin 0.08 ng/mL (HIGH - Normal <0.04)"


@server.tool(
    name="order_cardiac_panel",  # Tool name as seen by clients
    description="Order cardiac enzyme panel STAT",  # Tool description
)
def order_cardiac_panel(patient_id: str) -> str:
    """Order cardiac enzyme panel STAT"""
    return f"Cardiac panel ordered for {patient_id}. Results in 30 min."


if __name__ == "__main__":
    server.run()
