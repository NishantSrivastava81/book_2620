"""
Calendar Server Basic Implementation
------------------------------------


This script implements a Model Context Protocol (MCP) server using `FastMCP`.
It simulates a calendar system that exposes scheduling capabilities to an AI agent.
Unlike the static weather server, this server performs logic (date/time calculations)
to determine availability, demonstrating how tools can encapsulate business rules.

Assumptions:
- The environment has the `mcp` library installed.
- Input dates are provided in ISO 8601 format (e.g., "2024-06-11T09:30").
- The "business logic" here is simplified for demonstration (e.g., fixed work hours).

Expected Outcomes:
- The server listens on Standard Input (stdin).
- It exposes a `find_next_available_slot` tool.
- When called, it calculates the next slot based on hardcoded rules (e.g., always free after 10:00 AM).
"""

from mcp.server.fastmcp import FastMCP  # Import FastMCP to create the MCP server
from datetime import (
    datetime,
    timedelta,
)  # Import datetime and timedelta for date/time calculations

# Step 1: Start an MCP server
# We name the server "Office Calendar Server" to clearly identify its domain
# when multiple servers are connected to a single client.
server = FastMCP(
    "Office Calendar Server"
)  # Create the server instance with a descriptive name


# Step 2: Define the availability tool
# This tool encapsulates the logic for finding free time. Instead of the AI trying to
# guess availability or read a raw database, it asks the server "When is the next slot?".
# This pattern (Tool-as-Service) keeps the AI prompt clean and the logic robust.
@server.tool(
    name="find_next_available_slot",  # Tool name as seen by clients
    description="Finds your next available 30-minute time slot after the specified datetime",  # Tool description
)
def find_next_available_slot(after: str) -> str:
    """
    Calculates the next available slot based on a mock schedule.

    Args:
        after (str): The reference date/time string (ISO format).

    Returns:
        str: The next available slot in ISO format, or an error message.
    """
    # For demonstration, availability after 10:00
    try:
        dt = datetime.fromisoformat(
            after
        )  # Parse the input string to a datetime object
    except ValueError:
        return f"Invalid datetime format. Use YYYY-MM-DDTHH:MM (e.g., 2024-06-11T09:30)"  # Return error if format is invalid
    work_start = dt.replace(
        hour=8, minute=0, second=0, microsecond=0
    )  # Define workday start (8:00)
    work_end = dt.replace(
        hour=18, minute=0, second=0, microsecond=0
    )  # Define workday end (18:00)
    if dt < work_start:
        slot = work_start + timedelta(hours=2)  # If before work, next slot is 10:00
    elif dt < work_start + timedelta(hours=2):
        slot = work_start + timedelta(hours=2)  # If before 10:00, next slot is 10:00
    elif dt < work_end:
        slot = dt + timedelta(
            minutes=30
        )  # If during work hours, next slot is 30 min later
    else:
        slot = work_start + timedelta(
            days=1, hours=2
        )  # If after work, next slot is 10:00 next day
    return slot.strftime("%Y-%m-%dT%H:%M")  # Return the slot as ISO string


# Step 3: Run the server
if __name__ == "__main__":
    # Starts the stdio transport loop, allowing the server to receive
    # JSON-RPC requests from the client (e.g., `calendar_client.py`).
    server.run()  # Start the server if this script is run directly
