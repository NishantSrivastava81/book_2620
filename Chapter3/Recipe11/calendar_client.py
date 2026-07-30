"""
Calendar Client with AI Agent Integration
-----------------------------------------


This script demonstrates a more advanced MCP client that acts as an AI agent.
Instead of manually calling tools, it uses an LLM (Azure OpenAI) to:
1.  Understand natural language user requests.
2.  Decide which MCP tools to call (Function Calling).
3.  Execute those tools via the MCP session.
4.  Synthesize the tool outputs into a natural language response.

This "Agentic" pattern allows for complex workflows like "Schedule a meeting next Tuesday"
where the LLM handles the parameter extraction and logic.

Assumptions:
- An Azure OpenAI endpoint is available and configured in a `.env` file.
- A compatible MCP server script named `calendar_server.py` exists.
- The server exposes tools for calendar management (add_event, list_events, etc.).

Expected Outcomes:
- The script connects to the local MCP server.
- It discovers available tools and converts them into OpenAI-compatible function definitions.
- It enters a chat loop where the user can speak naturally.
- The agent autonomously calls calendar tools to fulfill requests.
"""

import os, sys, json, asyncio, traceback
from datetime import datetime
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncAzureOpenAI

# Resolve the server script path relative to THIS file, so the client works
# no matter which directory you launch it from (the server lives alongside it).
SERVER_SCRIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "calendar_server.py"
)

# Load environment variables and set system prompt with current date/time
# The system prompt grounds the AI with the current context (time),
# which is crucial for relative date calculations (e.g., "next Friday").
load_dotenv(dotenv_path=".env")
SYSTEM_PROMPT = (
    f"You are a helpful office assistant with access to scheduling tools. "
    f"The current date and time is: {datetime.now():%Y-%m-%d %H:%M:%S}."
)


def mcp_tool_to_openai_function(tool):
    """
    Convert MCP tool to OpenAI function schema.

    MCP and OpenAI use slightly different schemas for defining tools.
    This helper function bridges the gap, allowing the LLM to understand
    the tools exposed by the MCP server.
    """
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.inputSchema,
        },
    }


async def call_mcp_tool(session, tool_name, arguments):
    """Call an MCP tool and handle exceptions."""
    try:
        return await session.call_tool(tool_name, arguments=arguments)
    except Exception as exc:
        return f"Error calling tool: {exc}"


class ChatClient:
    """
    Handles chat with OpenAI and MCP tool integration.

    Encapsulates the state (message history, client configuration) and logic
    for the conversation loop. This separation of concerns makes the main loop cleaner.
    """

    def __init__(self, mcp_tools):
        self.deployment_name = os.environ["AZURE_OPENAI_MODEL"]
        self.client = AsyncAzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version="2024-12-01-preview",
        )
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.mcp_tools = mcp_tools

    async def process_response_stream(
        self, response_stream, mcp_session, functions, temperature=0
    ):
        """
        Stream and process OpenAI responses, handle tool calls recursively.

        Streaming provides a better user experience (low latency).
        Crucially, this method handles the "Tool Call" finish reason.
        If the AI wants to call a tool, we:
        1.  Pause generation.
        2.  Execute the tool via MCP.
        3.  Feed the result back to the AI.
        4.  Resume generation (recursively).
        """
        content, func_buf, func_name, func_id, collecting = [], "", "", "", False
        try:
            async for part in response_stream:
                for choice in part.choices:
                    if getattr(choice.delta, "content", None):
                        content.append(choice.delta.content)
                        print(choice.delta.content, end="", flush=True)
                    if getattr(choice.delta, "tool_calls", None):
                        for tc in choice.delta.tool_calls:
                            if tc.function.name:
                                func_name, func_id = tc.function.name, tc.id
                            if tc.function.arguments:
                                func_buf += tc.function.arguments
                                collecting = True
                    finish = getattr(choice, "finish_reason", None) or getattr(
                        choice.delta, "finish_reason", None
                    )
                    if finish == "tool_calls" and collecting:
                        args = json.loads(func_buf)
                        print(f"\n[Agent requested tool: {func_name}({args})]")
                        tool_result = await call_mcp_tool(mcp_session, func_name, args)
                        self.messages += [
                            {
                                "role": "assistant",
                                "tool_calls": [
                                    {
                                        "id": func_id,
                                        "function": {
                                            "name": func_name,
                                            "arguments": func_buf,
                                        },
                                        "type": "function",
                                    }
                                ],
                            },
                            {
                                "role": "tool",
                                "tool_call_id": func_id,
                                "name": func_name,
                                "content": str(tool_result),
                            },
                        ]
                        followup = await self.client.chat.completions.create(
                            model=self.deployment_name,
                            messages=self.messages,
                            tools=functions,
                            temperature=temperature,
                            stream=True,
                        )
                        async for _ in self.process_response_stream(
                            followup, mcp_session, functions, temperature
                        ):
                            yield _
                        return
                    elif finish == "stop":
                        if content:
                            print("\n[Agent Processing complete]\n")
                        return
        except Exception as exc:
            print(f"\nError in streaming: {exc}")
            traceback.print_exc()

    async def chat(self, user_input, mcp_session, functions, temperature=0):
        """Send user input to OpenAI and process the response stream."""
        self.messages.append({"role": "user", "content": user_input})
        response_stream = await self.client.chat.completions.create(
            model=self.deployment_name,
            messages=self.messages,
            tools=functions,
            temperature=temperature,
            stream=True,
        )
        async for _ in self.process_response_stream(
            response_stream, mcp_session, functions, temperature
        ):
            pass


async def main():
    """
    Main async app: connects to MCP server, lists tools, and starts chat loop.

    Expected Outcome:
    - Launches `calendar_server.py` as a subprocess.
    - Establishes the MCP session.
    - Translates MCP tools to OpenAI functions.
    - Runs the interactive REPL (Read-Eval-Print Loop) for the user.
    """
    server_params = StdioServerParameters(
        command=sys.executable, args=[SERVER_SCRIPT], env=None
    )
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as mcp_session:
            await mcp_session.initialize()

            # Discovery: Get tools from server
            tool_tuples = await mcp_session.list_tools()
            mcp_tools = [t for label, t in tool_tuples if label == "tools"][0]

            print("\nAvailable MCP tools:")
            for tool in mcp_tools:
                print(f"- {tool.name}: {tool.description}")

            # Adaptation: Convert to OpenAI format
            openai_functions = [mcp_tool_to_openai_function(tool) for tool in mcp_tools]

            chat_client = ChatClient(mcp_tools)
            while True:
                user_in = input(
                    "\nDescribe your scheduling need or type 'exit':\n> "
                ).strip()
                if not user_in or user_in.lower() == "exit":
                    break
                print("\nScheduling Agent started processing...\n")
                await chat_client.chat(user_in, mcp_session, openai_functions)


if __name__ == "__main__":
    asyncio.run(main())
