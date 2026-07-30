"""
Weather Server Basic Implementation
-----------------------------------


This script implements a Model Context Protocol (MCP) server using the `FastMCP` high-level API.
The goal is to demonstrate how to expose a Python function as an executable "tool" that an AI model or client can invoke.
- **FastMCP**: We use this class because it abstracts away the low-level details of the protocol (JSON-RPC, transport management), allowing us to focus on defining logic.
- **Statelessness**: The server is designed to be stateless, processing each request independently based on the input arguments.

Assumptions:
- The environment has the `mcp` library installed.
- This script will be executed by a client (like `weather_client_basic.py`) or an MCP-compliant host, not typically run manually by a user.

Expected Outcomes:
- When running, the server listens on Standard Input (stdin) for JSON-RPC messages.
- It advertises a `get_weather` tool to any connected client.
- When the tool is called, it returns a string based on the internal mock database.
"""

from mcp.server.fastmcp import FastMCP  # Import FastMCP to create an MCP server

# Step 1: Start an MCP server with a friendly name
# The server name helps in logging and identification during the handshake process.
server = FastMCP(
    "Weather Info Server"
)  # Create the server instance with a descriptive name


# Step 2: Define a weather tool (can be expanded or connected to real API)
# The `@server.tool` decorator automatically inspects the function signature (type hints) and docstring
# to generate the JSON schema required by the MCP protocol. This "code-first" approach ensures
# the documentation and implementation never drift apart.
@server.tool(
    name="get_weather",  # Tool name as seen by clients
    description="Returns the current weather for a given city",  # Tool description
)
def get_weather(city: str) -> str:
    """
    Returns mock weather data for a given city.

    Args:
        city (str): The name of the city to get weather for.

    Returns:
        str: Weather description or a message if city is not found.
    """
    mock_db = {
        "London": "light rain, 17°C",  # Mock weather for London
        "Madrid": "sunny, 27°C",  # Mock weather for Madrid
        "Berlin": "cloudy, 16°C",  # Mock weather for Berlin
        "Tokyo": "clear, 20°C",  # Mock weather for Tokyo
    }
    city = city.strip().title()  # Normalize city name input
    return mock_db.get(
        city, f"Sorry, no mock data for '{city}'."
    )  # Return weather or fallback message


# Step 3: Run the server over stdio (pipe-based communication)
if __name__ == "__main__":
    # `server.run()` starts the main event loop. By default, FastMCP uses stdio for transport,
    server.run()  # Start the server if this script is run directly
