# Recipe 1: Weather MCP Server and Client

## Overview

This recipe demonstrates the fundamentals of the **Model Context Protocol (MCP)** by building a simple weather information system. You'll learn how to create an MCP server that exposes a weather tool and a client that discovers and invokes that tool.

## What You'll Learn

- How to create an MCP server using **FastMCP**
- How to define and expose tools via the MCP protocol
- How to build an MCP client that connects to servers
- Understanding the MCP tool discovery and invocation lifecycle

## Prerequisites

- Python 3.10 or higher
- Basic understanding of Python async/await patterns

## Installation

Install the required MCP library:

```bash
pip install mcp
```

## Files in This Recipe

| File | Description |
|------|-------------|
| `weather_server.py` | MCP server that exposes a `get_weather` tool with mock weather data |
| `weather_client_basic.py` | MCP client that discovers tools and invokes the weather service |

## Architecture

```
┌─────────────────────┐     stdio      ┌─────────────────────┐
│  weather_client     │◄──────────────►│  weather_server     │
│  (MCP Client)       │   (JSON-RPC)   │  (MCP Server)       │
└─────────────────────┘                └─────────────────────┘
         │                                      │
         │ 1. Initialize session                │
         │ 2. Discover tools                    │
         │ 3. Call get_weather(city)            │
         │ 4. Receive weather result            │
         ▼                                      ▼
```

## How to Run

### Step 1: Navigate to the Recipe Directory

```bash
cd Chapter3/Recipe1
```

### Step 2: Run the Client

The client automatically launches the server as a subprocess:

```bash
python weather_client_basic.py
```

### Step 3: Interact with the System

1. The client will display available tools and their schemas
2. Enter a city name when prompted (e.g., `London`, `Madrid`, `Berlin`, `Tokyo`)
3. View the weather result returned by the server

## Example Output

```
Available Tools:
  - Name: get_weather
    Description: Returns the current weather for a given city
    Input Schema: {'type': 'object', 'properties': {'city': {'type': 'string'}}, 'required': ['city']}

Type a city name for weather: London

Weather in London: light rain, 17°C
```

## Supported Cities (Mock Data)

| City | Weather |
|------|---------|
| London | light rain, 17°C |
| Madrid | sunny, 27°C |
| Berlin | cloudy, 16°C |
| Tokyo | clear, 20°C |



## Next Steps

Continue to **Recipe 2** to learn how to build an AI-powered calendar agent that uses MCP tools with Azure OpenAI for natural language interactions.
