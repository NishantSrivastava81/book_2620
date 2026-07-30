# Recipe 3: Resume Screening with A2A (Agent-to-Agent) Framework

## Overview

This recipe demonstrates how to build a **multi-agent system** for automated resume screening using the **Agent-to-Agent (A2A) SDK**. You'll learn to create specialized agents that communicate with each other to parse resumes, screen candidates, and orchestrate complex HR workflows.

## What You'll Learn

- Understanding the A2A agent communication protocol
- Building specialized agents for different tasks
- Orchestrating multi-agent workflows with a host agent
- Agent discovery and inter-agent communication
- Modular agent design patterns

## Prerequisites

- Python 3.10 or higher
- A Google AI Studio API key for the ADK agents (https://aistudio.google.com/apikey)
- Jupyter Notebook environment
- Basic understanding of async Python

## Installation

The notebook installs required packages automatically:

```bash
pip install "a2a-sdk[http-server]>=1.1.0" "google-adk>=2.5.0" uvicorn httpx
```

This recipe targets **A2A Protocol v1.0**. 

## Files in This Recipe

| File | Description |
|------|-------------|
| `Resume_Screening_A2A_SDK.ipynb` | Interactive Jupyter notebook with complete A2A implementation |

## Multi-Agent Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        HOST AGENT (Orchestrator)                     │
│                        Port: 10032                                   │
│   - Understands user intent                                         │
│   - Discovers available agents                                      │
│   - Coordinates workflow between agents                             │
└─────────────────────┬───────────────────────┬───────────────────────┘
                      │                       │
          A2A Protocol│                       │A2A Protocol
                      ▼                       ▼
┌─────────────────────────────┐   ┌─────────────────────────────┐
│   RESUME PARSER AGENT       │   │   SCREENING AGENT           │
│   Port: 10030               │   │   Port: 10031               │
│                             │   │                             │
│   - Extracts candidate info │   │   - Scores candidates       │
│   - Parses resume files     │   │   - Matches skills          │
│   - Returns structured JSON │   │   - Ranks by requirements   │
└─────────────────────────────┘   └─────────────────────────────┘
```

## How to Run

### Step 1: Open the Notebook

Open `Resume_Screening_A2A_SDK.ipynb` in Jupyter Notebook or VS Code.

### Step 2: Configure Google API (Optional)

If using Gemini models, set up your Google API credentials.

### Step 3: Run All Cells

Execute the notebook cells in order:

1. **Installation**: Installs required packages
2. **Imports**: Loads dependencies and applies async patches
3. **Infrastructure**: Creates agent executor and server factory
4. **Agent Definitions**: Defines Resume Parser, Screening, and Host agents
5. **Server Startup**: Launches all agents as background servers
6. **Testing**: Runs discovery and workflow tests

## Workflow Example

### Complete Resume Screening Flow

```
User Request:
"Screen these resumes for a Python Developer position:
 - alice-smith-resume.pdf
 - bob-lee-resume.pdf  
 - carol-jones-resume.pdf"

Host Agent Workflow:
1. Discovers available agents via A2A protocol
2. Sends resumes to Resume Parser Agent
3. Collects parsed candidate profiles
4. Sends profiles + requirements to Screening Agent
5. Returns ranked shortlist to user
```

## Agent Details

### Resume Parser Agent (Port 10030)

**Purpose**: Extracts structured information from resumes

**Input**: Resume file name or content

**Output**: JSON with candidate profile
```json
{
    "name": "Alice Smith",
    "email": "alice@email.com",
    "skills": ["Python", "Machine Learning", "SQL"],
    "experience": 4,
    "title": "Data Scientist"
}
```

### Screening Agent (Port 10031)

**Purpose**: Evaluates and ranks candidates against job requirements

**Scoring Formula**:
- Skill Match Score = (matched_skills / required_skills) × 70
- Experience Score = min(experience × 5, 30) if experience ≥ minimum
- Total Score = Skill Match + Experience Score
- Threshold: Only candidates with score > 50 are included

**Output**: JSON with ranked shortlist
```json
{
    "shortlist": [
        {"name": "Alice Smith", "score": 85, "skills_matched": ["Python", "SQL"], "experience": 4}
    ],
    "total_candidates_evaluated": 3,
    "candidates_passed_threshold": 1
}
```

### Host Agent (Port 10032)

**Purpose**: Orchestrates the complete screening workflow

**Capabilities**:
- Agent discovery via `list_remote_agents`
- Task delegation via `create_task`
- Workflow coordination and result aggregation

## Mock Candidate Profiles

| File Name | Candidate | Skills | Experience |
|-----------|-----------|--------|------------|
| alice-*.pdf | Alice Smith | Python, ML, SQL | 4 years |
| bob-*.pdf | Bob Lee | Java, Cloud, SQL | 6 years |
| carol-*.pdf | Carol Jones | JavaScript, React | 1 year |
| dave-*.pdf | Dave Kim | TypeScript, Vue.js | 1 year |

## Key A2A Concepts

### Agent Card (Metadata)

```python
AgentCard(
    name="Resume Parser Agent",
    description="Extracts structured candidate information",
    version="1.0.0",
    supported_interfaces=[
        AgentInterface(protocol_binding="JSONRPC", url="http://localhost:10030/"),
    ],
    capabilities=AgentCapabilities(streaming=True),
    skills=[AgentSkill(id="parse_resume", name="Parse Resume", ...)],
)
```

### Agent Discovery

```python
# Fetch agent capabilities from /.well-known/agent-card.json
async with httpx.AsyncClient() as http:
    card = await A2ACardResolver(httpx_client=http, base_url=agent_url).get_agent_card()
```

### Inter-Agent Communication

```python
# Send task to another agent
result = await a2a_client.create_task(
    "http://localhost:10030",
    "Parse the resume file: alice-resume.pdf"
)
```

Internally this streams `StreamResponse` chunks, each carrying exactly one of
`task`, `message`, `status_update` or `artifact_update`:

```python
client = await create_client(card, ClientConfig(httpx_client=http, streaming=True))
async for chunk in client.send_message(SendMessageRequest(message=...)):
    if chunk.HasField("artifact_update"):
        print(get_artifact_text(chunk.artifact_update.artifact))
```

## Testing the System

The notebook includes four test stages:

| Test | Description |
|------|-------------|
| Agent Discovery | Verify all agents are running and discoverable |
| Direct Resume Parsing | Test Resume Parser Agent independently |
| Direct Screening | Test Screening Agent with parsed candidates |
| Complete Workflow | Test end-to-end orchestration via Host Agent |

## Extending This Recipe

- **Add Interview Agent**: Schedule interviews for shortlisted candidates
- **Add Feedback Agent**: Collect and process interviewer feedback
- **Real Resume Parsing**: Integrate PDF parsing libraries (PyPDF2, pdfplumber)
- **Database Integration**: Store candidates and results in a database
- **Custom Scoring**: Implement weighted scoring algorithms

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Port already in use | Change port numbers in server creation functions |
| Agent not discoverable | Check if server thread is alive; `wait_until_ready` polls the agent card |
| Timeout errors | Increase `default_timeout` in A2AToolClient |
| JSON parse errors | Check agent response format; `parse_json_response` strips ```json fences |
| `No API key was provided` | Set `GOOGLE_API_KEY` before starting the agent servers |
| `ImportError: A2AStarletteApplication` | You are on `a2a-sdk 0.3.x`; upgrade to `>=1.1.0` |
| `InvalidAgentResponseError` | An executor mixed `Message` and `Task` events; see the v1.0 streaming rules |

## Key Differences from Previous Recipes

| Aspect | Recipe 1-2 | Recipe 3 |
|--------|------------|----------|
| Protocol | MCP (stdio) | A2A (HTTP) |
| Agent count | Single server | Multi-agent system |
| Communication | Client-server | Agent-to-agent |
| Orchestration | Manual/LLM | Host agent |
| Transport | stdio pipes | HTTP REST |

## A2A vs MCP Comparison

| Feature | MCP | A2A |
|---------|-----|-----|
| Purpose | Tool exposure | Agent collaboration |
| Transport | stdio, HTTP | HTTP REST |
| Discovery | Tool listing | Agent cards |
| Communication | Client → Server | Agent ↔ Agent |
| Use case | Single agent tools | Multi-agent workflows |


