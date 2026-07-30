from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

@CrewBase
class ContentGeneratorCrew():
  """Content Generator Crew"""

  agents: List[BaseAgent]
  tasks: List[Task]

  @agent
  def researcher(self) -> Agent:
    return Agent(
      config=self.agents_config['researcher'],
      tools=[SerperDevTool()],
      verbose=True
    )

  @agent
  def outliner(self) -> Agent:
    return Agent(config=self.agents_config['outliner'], verbose=True)

  @agent
  def writer(self) -> Agent:
    return Agent(config=self.agents_config['writer'], verbose=True)

  @agent
  def editor(self) -> Agent:
    return Agent(config=self.agents_config['editor'], verbose=True)

  @task
  def research_task(self) -> Task:
    return Task(config=self.tasks_config['research_task'])

  @task
  def outline_task(self) -> Task:
    return Task(config=self.tasks_config['outline_task'])

  @task
  def writing_task(self) -> Task:
    return Task(config=self.tasks_config['writing_task'])

  @task
  def editing_task(self) -> Task:
    return Task(config=self.tasks_config['editing_task'], output_file="output/final_article.md")

  @crew
  def crew(self) -> Crew:
    return Crew(
      agents=self.agents,
      tasks=self.tasks,
      process=Process.sequential,
      verbose=True,
    )
