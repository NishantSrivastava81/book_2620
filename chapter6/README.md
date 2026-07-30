# Chapter 6: Multi-Agent Systems and Agentic Frameworks

Nine recipes that build working multi-agent systems across four frameworks: **CrewAI**, **SuperAGI**, **LlamaIndex** and **CAMEL-AI**. Every recipe runs against **Azure OpenAI**.

The recipes are ordered so the orchestration gets less prescriptive as you go. CrewAI makes you declare the sequence; LlamaIndex lets agents decide their own handoffs; CAMEL-AI drops the orchestration layer entirely. Run them in order and that progression is the through-line.

---

## Recipes at a Glance

| # | Folder | Framework | What it builds | Format |
| --- | --- | --- | --- | --- |
| 6.1 | [recipe1](recipe1/recipe1) | CrewAI | Research crew that writes a report on a topic | Project |
| 6.2 | [Recipe2](Recipe2/content_generator) | CrewAI | Four-stage content pipeline: research, outline, write, edit | Project |
| 6.3 | [Recipe3](Recipe3/hr_screening_flow) | CrewAI Flows | HR screening flow that scores candidates against a job spec | Project |
| 6.4 | [Recipe4](Recipe4/Recipe4.ipynb) | CrewAI | GitHub repository summariser with custom API tools | Notebook |
| 6.5 | [Recipe5](Recipe5/Recipe5.ipynb) | CrewAI | Decision-making under uncertainty using `reasoning=True` | Notebook |
| 6.6 | [Recipe6](Recipe6/Recipe6.ipynb) | SuperAGI | Server-hosted finance analyst agent | Notebook |
| 6.7 | [Recipe7](Recipe7/recipe7.ipynb) | LlamaIndex | Marketing team with agent-driven handoffs | Notebook |
| 6.8 | [Recipe8](Recipe8/Recipe8.ipynb) | LlamaIndex | Research bot with persistent memory | Notebook |
| 6.9 | [Recipe9](Recipe9/Recipe9.ipynb) | CAMEL-AI | Job search assistant with function tools | Notebook |

Recipe 6.5 ships two notebooks. `Recipe5.ipynb` is the main one (agents reason with no tools); `Recipe5_Simplified.ipynb` solves the same scenario with custom scoring tools so you can compare.

---

## Setup

### 1. Python version

Use **Python 3.10, 3.11 or 3.12**. CrewAI declares `>=3.10,<3.14`, and several of its transitive dependencies do not yet publish wheels for 3.13+. Python 3.11 is the version these recipes were validated on.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```powershell
pip install "crewai[tools]" "crewai[azure-ai-inference]" `
            llama-index-core llama-index-llms-azure-openai llama-index-embeddings-azure-openai `
            camel-ai `
            requests numpy pandas python-dotenv ipykernel
```

`crewai[azure-ai-inference]` is not optional. CrewAI 1.x routes any model named `azure/...` through a native Azure provider, and without that extra you get:

```
ImportError: Azure AI Inference native provider not available
```

> **Recipe 6.6 needs its own environment.** `superagi-client` pins Pydantic 1.x while every other framework here needs Pydantic 2.x. Installing it alongside the rest will break Recipes 6.1-6.5 and 6.7-6.9. See that recipe's notes.

### 3. Configure credentials

Copy the template and fill it in:

```powershell
Copy-Item .env.example .env
```

Then edit `.env` with the values from **Azure portal -> your Azure OpenAI resource -> Keys and Endpoint**.

Every recipe reads this one file. There is no per-recipe `.env`.

```
AZURE_API_KEY=<your key>
AZURE_API_BASE=https://<your-resource>.openai.azure.com/
AZURE_API_VERSION=2024-12-01-preview

AZURE_OPENAI_API_KEY=<the same key>
AZURE_OPENAI_ENDPOINT=https://<your-resource>.openai.azure.com/
OPENAI_API_VERSION=2024-12-01-preview

AZURE_OPENAI_DEPLOYMENT=gpt-4.1
MODEL=azure/gpt-4.1
```

