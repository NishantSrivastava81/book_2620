# Recipe 32: Crew of human resources screeners

Recipes 6.1 and 6.2 were crews: a fixed list of tasks, run once, top to bottom. This recipe introduces **CrewAI Flows**, which add the layer above that.

A Flow is ordinary Python with typed state and event decorators. It can loop, branch, call a crew several times with different inputs, and carry data between steps. Here it screens three candidates against one job spec by invoking the same two-agent crew once per candidate.

That is the distinction worth holding onto:

> **Crew** = a team that does one job.
> **Flow** = the process that decides which jobs to run, in what order, with what data.

## Structure

```
src/hr_screening_flow/
├── main.py                          the Flow: state, steps, orchestration
└── crews/
    └── screening_crew/
        ├── screening_crew.py        the Crew: two agents, two tasks
        └── config/
            ├── agents.yaml          resume_reviewer, interviewer
            └── tasks.yaml           review_resume_task, generate_report_task
```

Note that `agents.yaml` and `tasks.yaml` live under `crews/screening_crew/config/`, not directly under `src/hr_screening_flow/config/`. A Flow can own several crews, so each crew keeps its own config alongside it.

## How the Flow Works

[main.py](src/hr_screening_flow/main.py) defines three Pydantic models and one Flow class:

```python
class HRScreeningState(BaseModel):
    job_criteria: JobCriteria = None
    candidates: List[Candidate] = []
    screening_reports: Dict[str, str] = {}

class HRScreeningFlow(Flow[HRScreeningState]):
    @start()
    def get_user_input(self): ...

    @listen(get_user_input)
    def process_resumes(self, state): ...
```

- `@start()` marks the entry point. It populates `self.state` with the job spec and three sample candidates.
- `@listen(get_user_input)` runs when that step completes, receiving its return value.
- `self.state` is typed and shared across steps, which is the main practical advantage over passing dictionaries around.

`process_resumes` loops over the candidates and calls `ScreeningCrew().crew().kickoff(inputs={...})` for each one. Three candidates means three crew runs, six LLM tasks total.

## The Crew

Two agents, run sequentially:

| Agent | Task | Does |
| --- | --- | --- |
| `resume_reviewer` | `review_resume_task` | Scores the resume against the job criteria, lists strengths and gaps |
| `interviewer` | `generate_report_task` | Turns that review into a screening report with a shortlist recommendation |

`generate_report_task` declares `context=[self.review_resume_task()]` in [screening_crew.py](src/hr_screening_flow/crews/screening_crew/screening_crew.py), which is what passes the reviewer's output to the interviewer explicitly rather than relying on task ordering.

## Prerequisites

Set up the shared environment and credentials first: see the [chapter README](../../README.md).

## Running It

```powershell
cd Recipe3\hr_screening_flow
pip install -e .
crewai run
```

Or without the CLI:

```powershell
python -c "from hr_screening_flow.main import kickoff; kickoff()"
```

Expect a few minutes: three candidates times two LLM tasks each.

## Output

All three reports are concatenated into [output/screening_reports.md](output/screening_reports.md), one `## Candidate: <name>` section each. The file is overwritten on every run.

## Visualising the Flow

```powershell
python -c "from hr_screening_flow.main import plot; plot()"
```

This writes [hr_screening_flow.html](hr_screening_flow.html), an interactive graph of the steps and their `@listen` edges. Useful once a flow has enough branches that reading the decorators stops being easy.

## Using Your Own Candidates

The sample data is hardcoded in `get_user_input`. Replace it with whatever source you have:

```python
@start()
def get_user_input(self):
    self.state.job_criteria = JobCriteria(
        title="Data Engineer",
        description="Looking for a Data Engineer with Spark, Airflow and Azure experience."
    )
    self.state.candidates = [
        Candidate(name=row["name"], resume=row["resume"])
        for row in load_applicants_from_ats()
    ]
    return self.state
```

The models mean a malformed record fails immediately with a clear validation error, rather than three minutes later inside a prompt.

## Extending the Flow

Add a third step by listening to the second:

```python
@listen(process_resumes)
def rank_candidates(self, result):
    """Compare the reports and produce a ranked shortlist."""
    ...
```

This is where Flows pay off. Ranking needs *all three* reports, so it cannot be a task inside a per-candidate crew. It has to sit at the orchestration layer, and `self.state.screening_reports` already has everything it needs.

## A Note on Fairness

This recipe screens people. Before doing anything like it for real, be aware that a language model asked to rank candidates will reproduce the biases in its training data, and that automated screening is regulated in several jurisdictions (the EU AI Act classifies employment screening as high-risk). Treat the output as one input to a human decision, keep the reports auditable, and test for disparate impact across groups before deploying anything.

## Troubleshooting

**`ModuleNotFoundError: hr_screening_flow`**
Run `pip install -e .` from this folder first, or set `PYTHONPATH` to `src`.

**Reports contain garbled characters like `requirement?s`**
Fixed in this version: the output file is now opened with `encoding="utf-8"`. Without it, Windows defaults to cp1252 and mangles any character the model emits outside that range.

**`ImportError: Azure AI Inference native provider not available`**
`pip install "crewai[azure-ai-inference]"`.

**The flow runs but `output/` is empty**
`process_resumes` creates the directory with `os.makedirs("output", exist_ok=True)` relative to the **current working directory**. Run from this folder, not from the chapter root.
