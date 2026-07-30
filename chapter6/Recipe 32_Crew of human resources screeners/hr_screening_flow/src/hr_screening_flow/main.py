#!/usr/bin/env python  
import json  
import os  
from typing import List, Dict  
from pydantic import BaseModel, Field  
from crewai import LLM  
from crewai.flow.flow import Flow, listen, start  
from hr_screening_flow.crews.screening_crew.screening_crew import ScreeningCrew  
  
# Define our models for structured data  
class Candidate(BaseModel):  
    name: str = Field(description="Name of the candidate")  
    resume: str = Field(description="Resume text of the candidate")  
  
class JobCriteria(BaseModel):  
    title: str = Field(description="Title of the job")  
    description: str = Field(description="Description of the job criteria")  
  
# Define our flow state  
class HRScreeningState(BaseModel):  
    job_criteria: JobCriteria = None  
    candidates: List[Candidate] = []  
    screening_reports: Dict[str, str] = {}  
  
class HRScreeningFlow(Flow[HRScreeningState]):  
    """Flow for HR screening process"""  
  
    @start()  
    def get_user_input(self):  
        """Get input from the user about job criteria and candidate details"""  
        print("\n=== HR Screening Process (Sample Input) ===\n")

        # Sample job criteria
        self.state.job_criteria = JobCriteria(
            title="Software Engineer",
            description="Looking for a Software Engineer with experience in Python, REST APIs, and cloud platforms."
        )

        # Sample candidates
        self.state.candidates = [
            Candidate(
                name="Alice Smith",
                resume="Experienced Python developer with 5 years in backend systems, REST API design, and AWS cloud deployments."
            ),
            Candidate(
                name="Bob Johnson",
                resume="Full-stack engineer skilled in JavaScript, Python, and Azure. Built scalable web apps and microservices."
            ),
            Candidate(
                name="Carol Lee",
                resume="Recent graduate with internship experience in Python scripting and basic knowledge of RESTful APIs."
            )
        ]

        print(f"\nScreening {len(self.state.candidates)} candidates for the job '{self.state.job_criteria.title}'...\n")
        return self.state
  
    @listen(get_user_input)  
    def process_resumes(self, state):  
        """Process each resume and generate screening reports"""  
        print("Processing resumes and generating reports...")  
  
        for candidate in state.candidates:  
            print(f"Processing resume for candidate: {candidate.name}")  
  
            # Run the screening crew for this candidate  
            result = ScreeningCrew().crew().kickoff(inputs={  
                "candidate_name": candidate.name,  
                "resume_text": candidate.resume,  
                "job_criteria": state.job_criteria.description,  
                "resume_review_summary": ""  
            })  
  
            # Store the screening report  
            self.state.screening_reports[candidate.name] = result.raw  
            print(f"Screening report generated for candidate: {candidate.name}")  
  
        # Compile all reports  
        reports_content = ""  
        for name, report in self.state.screening_reports.items():  
            reports_content += f"\n\n## Candidate: {name}\n\n{report}\n\n"  
  
        # Ensure output directory exists before saving  
        os.makedirs("output", exist_ok=True)  
  
        # Save the reports to a file  
        with open("output/screening_reports.md", "w", encoding="utf-8") as f:  
            f.write(reports_content)  
  
        print("\nScreening reports compiled and saved to output/screening_reports.md")  
        return "HR screening process completed successfully"  
  
def kickoff():  
    """Run the HR screening flow"""  
    HRScreeningFlow().kickoff()  
    print("\n=== Flow Complete ===")  
    print("Screening reports are ready in the output directory.")  
    print("Open output/screening_reports.md to view them.")  
  
def plot():  
    """Generate a visualization of the flow"""  
    flow = HRScreeningFlow()  
    flow.plot("hr_screening_flow")  
    print("Flow visualization saved to hr_screening_flow.html")  
  
if __name__ == "__main__":  
    kickoff()  