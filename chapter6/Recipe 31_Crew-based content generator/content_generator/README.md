# Recipe 6.2: Content Generation Pipeline

Recipe 6.1 had two agents. This one has four, and it introduces the first **external tool**. The result is a content pipeline that mirrors how an actual editorial team works:

| Agent | Role | Tool | Produces |
| --- | --- | --- | --- |
| `researcher` | Content Research Specialist | `SerperDevTool` (web search) | 5-10 facts and stats |
| `outliner` | Content Strategist | none | A structured markdown outline |
| `writer` | Long-Form Content Writer | none | A 700-1000 word draft |
| `editor` | Content Editor | none | The polished final article |

Only the researcher gets a tool. That is a deliberate design choice worth noticing: giving every agent web search would let the writer wander off and re-research mid-draft. Narrow the tools, narrow the behaviour.

Tasks run sequentially and each one receives the previous output as context, so the outliner sees the research, the writer sees the outline, and the editor sees the draft.

## Prerequisites

Set up the shared environment and credentials first: see the [chapter README](../../README.md).

### The Serper key

The researcher uses `SerperDevTool`, which needs a **Serper** API key (free tier available at [serper.dev](https://serper.dev)):

```
SERPER_API_KEY=<your key>
```

Add it to `chapter6/.env`.

**What happens without it:** the crew still runs to completion. The researcher falls back on the model's own knowledge, and the "sources" it cites in the final article may be plausible-looking but fabricated URLs. If you are going to publish anything this pipeline produces, set the key.

## Running It

```powershell
cd Recipe2\content_generator
pip install -e .
crewai run
```

Or without the CLI:

```powershell
python -c "from content_generator.main import run; run()"
```

## Output

The final article is written to [output/final_article.md](output/final_article.md). Only the editing task declares `output_file`, so the intermediate research, outline and draft exist only in the run log. If you want to inspect them, add `output_file` to those tasks in [crew.py](src/content_generator/crew.py).

## Changing the Topic

Edit `inputs` in [main.py](src/content_generator/main.py):

```python
inputs = {
    'topic': 'The Rise of Small Language Models (SLMs)'
}
```

Unlike Recipe 6.1, only the tasks are parameterised here; the agent roles are fixed. That is the more common arrangement: the team stays the same, the brief changes.

## Adding a Fifth Stage

The pattern for extending the pipeline is three edits, always in the same order:

1. Add an agent block to [agents.yaml](src/content_generator/config/agents.yaml).
2. Add a task block to [tasks.yaml](src/content_generator/config/tasks.yaml), naming the agent as its owner.
3. Add matching `@agent` and `@task` methods to [crew.py](src/content_generator/crew.py).

The decorators collect the methods automatically, so `Crew(agents=self.agents, tasks=self.tasks, ...)` picks up the new ones in declaration order without further changes.

## Troubleshooting

**The article cites URLs that 404**
`SERPER_API_KEY` is not set, so the researcher invented them. See above.

**`ImportError: Azure AI Inference native provider not available`**
`pip install "crewai[azure-ai-inference]"`.

**The article is much shorter than 700 words**
`expected_output` in `tasks.yaml` states the length, but it is a prompt, not a constraint. If length matters, say so again in the `description` and in the editor's task.

**Tasks run in the wrong order**
Order comes from the sequence in which `@task` methods appear in `crew.py`, not from the YAML. Reorder the methods.
