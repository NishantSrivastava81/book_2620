# Recipe 2: AI-Powered Calendar Agent with MCP

## Overview

This recipe demonstrates how to build an **AI agent** that uses the Model Context Protocol (MCP) to interact with a calendar scheduling system. The agent uses **Azure OpenAI** to understand natural language requests and automatically calls MCP tools to fulfill scheduling tasks.

## What You'll Learn

- How to create an MCP server with business logic (scheduling rules)
- How to integrate MCP tools with Azure OpenAI function calling
- Building an agentic loop that autonomously calls tools
- Streaming responses for better user experience

## Prerequisites

- Python 3.10 or higher
- Azure OpenAI service access with a deployed model
- Basic understanding of async Python and OpenAI APIs

## Installation

Install the required dependencies:

```bash
pip install mcp openai python-dotenv
```

## Environment Setup

Create a `.env` file in the `Recipe2` directory with your Azure OpenAI credentials:

```env
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_MODEL=your-deployment-name
```

## Files in This Recipe

| File | Description |
|------|-------------|
| `calendar_server.py` | MCP server that exposes a `find_next_available_slot` tool |
| `calendar_client.py` | AI agent client that uses Azure OpenAI with MCP tool integration |
| `.env` | Environment variables for Azure OpenAI configuration (create this) |

## Architecture

```
┌─────────────────────┐                     ┌─────────────────────┐
│   User              │                     │   Azure OpenAI      │
│   (Natural Language)│                     │   (GPT Model)       │
└─────────┬───────────┘                     └──────────┬──────────┘
          │                                            │
          ▼                                            │
┌─────────────────────┐     Function Call              │
│  calendar_client.py │◄────────────────────          ─┘
│  (AI Agent)         │
└─────────┬───────────┘
          │ MCP Protocol (stdio)
          ▼
┌─────────────────────┐
│  calendar_server.py │
│  (MCP Server)       │
│  - Business Logic   │
│  - Scheduling Rules │
└─────────────────────┘
```

## How to Run

### Step 1: Navigate to the Recipe Directory

```bash
cd Chapter3/Recipe2
```

### Step 2: Configure Environment

Create your `.env` file with Azure OpenAI credentials (see Environment Setup above).

### Step 3: Run the Calendar Agent

```bash
python calendar_client.py
```

### Step 4: Interact with the Agent

Use natural language to interact with the scheduling system:

```
Describe your scheduling need or type 'exit':
> When is my next available slot?

Scheduling Agent started processing...
[Agent requested tool: find_next_available_slot({"after": "2024-12-02T10:30"})]
Your next available 30-minute slot is at 2024-12-02T11:00.
[Agent Processing complete]
```

## Example Interactions

| User Input | Agent Action |
|------------|--------------|
| "When can I schedule a meeting?" | Calls `find_next_available_slot` with current time |
| "Find a slot after 2pm tomorrow" | Parses natural language and calls tool with appropriate datetime |
| "What's my next free time?" | Uses current context to find availability |

## Key Concepts

### MCP Tool with Business Logic

```python
@server.tool(name="find_next_available_slot", description="Finds next available 30-minute slot")
def find_next_available_slot(after: str) -> str:
    # Business rules: Work hours 8:00-18:00, slots after 10:00 AM
    dt = datetime.fromisoformat(after)
    # ... scheduling logic ...
    return slot.strftime("%Y-%m-%dT%H:%M")
```

### MCP-to-OpenAI Function Conversion

```python
def mcp_tool_to_openai_function(tool):
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.inputSchema,
        },
    }
```

### Agentic Tool Loop

```python
# 1. LLM decides to call a tool
if finish == "tool_calls":
    # 2. Execute tool via MCP
    tool_result = await session.call_tool(func_name, arguments=args)
    
    # 3. Feed result back to LLM
    messages.append({"role": "tool", "content": str(tool_result)})
    
    # 4. LLM continues processing (recursive)
```

## Scheduling Rules

The calendar server implements these mock business rules:

| Condition | Next Available Slot |
|-----------|---------------------|
| Before work hours (< 8:00) | 10:00 AM same day |
| Early morning (8:00-10:00) | 10:00 AM same day |
| During work hours (10:00-18:00) | 30 minutes from now |
| After work hours (> 18:00) | 10:00 AM next day |

## Extending This Recipe

- **Add more calendar tools**: Implement `add_event`, `list_events`, `cancel_event`
- **Connect to real calendar**: Integrate with Google Calendar or Microsoft Graph API
- **Multi-tool workflows**: Chain multiple tool calls for complex scheduling tasks
- **Add memory**: Store conversation history for context-aware scheduling


## Key Differences from Recipe 1

| Aspect | Recipe 1 | Recipe 2 |
|--------|----------|----------|
| Tool invocation | Manual user input | AI-driven (function calling) |
| User interaction | Structured prompts | Natural language |
| Business logic | Simple lookup | Date/time calculations |
| LLM integration | None | Azure OpenAI |

## Next Steps

Continue to **Recipe 3** to learn about multi-agent systems using the A2A (Agent-to-Agent) framework for complex workflows like resume screening.
