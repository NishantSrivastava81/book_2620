
from crewai import Agent, Crew, Process, Task  
from crewai.project import CrewBase, agent, crew, task  
from crewai.agents.agent_builder.base_agent import BaseAgent  
from typing import List  
  
@CrewBase  
class ScreeningCrew():  
    """HR screening crew"""  
    agents: List[BaseAgent]  
    tasks: List[Task]  
  
    @agent  
    def resume_reviewer(self) -> Agent:  
        return Agent(  
            config=self.agents_config['resume_reviewer'],  
            verbose=True  
        )  
  
    @agent  
    def interviewer(self) -> Agent:  
        return Agent(  
            config=self.agents_config['interviewer'],     
            verbose=True  
        )  
  
    @task  
    def review_resume_task(self) -> Task:  
        return Task(  
            config=self.tasks_config['review_resume_task']     
        )  
  
    @task  
    def generate_report_task(self) -> Task:  
        return Task(  
            config=self.tasks_config['generate_report_task'],     
            context=[self.review_resume_task()]  
        )  
  
    @crew  
    def crew(self) -> Crew:  
        """Creates the HR screening crew"""  
        return Crew(  
            agents=self.agents,  
            tasks=self.tasks,  
            process=Process.sequential,  
            verbose=True,  
        )  