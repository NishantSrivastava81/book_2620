"""
Weather Client Basic Implementation
-----------------------------------


This script serves as a reference implementation for a Model Context Protocol (MCP) client.
It is designed to demonstrate the core lifecycle of an MCP interaction:
1.  **Connection**: Establishing a transport layer (Stdio) to a server process.
2.  **Initialization**: Performing the handshake to negotiate capabilities.
3.  **Discovery**: Dynamically querying the server for available tools.
4.  **Execution**: Invoking a specific tool based on user input.

Assumptions:
- A compatible MCP server script named `weather_server.py` exists in the same directory.
- The server exposes a tool named `get_weather` that accepts a `city` argument.
- The Python environment has the `mcp` package installed.

Expected Outcomes:
- The script will launch `weather_server.py` as a subprocess.
- It will print the schema of the `get_weather` tool to the console.
- It will prompt the user for a city name.
- It will output the simulated weather report for that city.
"""

from mcp import (
    ClientSession,
    StdioServerParameters,
)  # Import MCP client session and server parameter classes
from mcp.client.stdio import (
    stdio_client,
)  # Import stdio client for communication with the server
import asyncio  # Import asyncio for asynchronous programming
import os  # Import os to build a path relative to this file
import sys  # Import sys to reuse the current Python interpreter

# Resolve the server script path relative to THIS file, so the client works
# no matter which directory you launch it from (the server lives alongside it).
SERVER_SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "weather_server.py"
)

# Step 1: Configure launch of the server as a subprocess
# We use StdioServerParameters to configure the server execution.
# This approach treats the server as a local subprocess, communicating via standard input/output streams.
# This is simple to set up for local development and testing without needing network ports.
server_params = StdioServerParameters(
    command=sys.executable,  # Use the same Python interpreter running this client (the venv one)
    args=[SERVER_SCRIPT],  # Absolute path to the server script
    env=None,  # Environment variables (None means inherit current environment)
)


async def run():
    """
    Main execution flow.
    The use of `asyncio` and `async with` context managers ensures that resources (streams, sessions)
    are properly managed and cleaned up, even if errors occur.
    """
    # Connect to the server using stdio (pipes) as a subprocess
    async with stdio_client(server_params) as (read, write):
        # Create a client session using the read/write streams
        async with ClientSession(read, write) as session:
            await session.initialize()  # Initialize the session (handshake)

            # Step 2: Discover available tools ("get_weather" is shown)
            # Dynamic discovery allows the client to adapt to different servers or updated server capabilities
            # without code changes. We inspect the 'tools' list to understand what actions are possible.
            tools = (
                await session.list_tools()
            )  # Request the list of available tools from the server
            print("\nAvailable Tools:")  # Print header for tool list
            for tool in tools.tools:  # Iterate through each tool
                print(f"  - Name: {tool.name}")  # Print tool name
                print(f"    Description: {tool.description}")  # Print tool description
                print(
                    f"    Input Schema: {tool.inputSchema}\n"
                )  # Print tool input schema

            # Step 3: Ask user for input and call the tool
            # Expected Outcome: The server processes the request and returns a structured result.
            # We parse this result to present a user-friendly message.
            city = input("Type a city name for weather: ")  # Prompt user for city name
            result = await session.call_tool(
                "get_weather",  # Name of the tool to call
                arguments={"city": city},  # Arguments for the tool (city name)
            )
            # Extract only the weather text from the result
            weather_text = (
                result.content[
                    0
                ].text  # Get the text from the first content item if available
                if hasattr(result, "content")
                and result.content
                and hasattr(result.content[0], "text")
                else str(result)  # Fallback: convert result to string
            )
            print(
                f"\nWeather in {city.title()}: {weather_text}\n"
            )  # Print the weather result


if __name__ == "__main__":
    asyncio.run(run())  # Run the async main function if script is executed directly
