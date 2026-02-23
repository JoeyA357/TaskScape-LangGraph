"""
Schedule Planner Agent
Generates optimal weekly schedules considering constraints
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field
from typing import List
import os

# Structured Output Model for Schedule Analysis
class ScheduleAnalysis(BaseModel):
    """Analysis of a generated schedule"""
    feasible: bool = Field(description="Can all tasks be scheduled?")
    total_scheduled_hours: float = Field(description="Total hours scheduled this week")
    busiest_day: str = Field(description="Day with most scheduled time")
    conflicts: List[str] = Field(description="List of any scheduling conflicts found")
    recommendations: List[str] = Field(description="Suggestions to improve the schedule")
    workload_balanced: bool = Field(description="Is workload evenly distributed?")


def create_schedule_planner():
    """
    Creates the schedule planner agent.
    
    This agent:
    1. Generates weekly schedules
    2. Avoids time conflicts
    3. Respects priorities and deadlines
    4. Balances workload across days
    5. Provides structured analysis using SOM
    """
    
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment")
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=api_key,
        temperature=0.2,  # Lower temperature for more deterministic scheduling
        max_retries=0,
    )
    
    # Create structured output version for analysis
    structured_llm = llm.with_structured_output(ScheduleAnalysis)
    
    system_prompt = """You are a schedule planning assistant for TaskScape.

Your responsibilities:
1. Generate optimal weekly schedules for tasks
2. Avoid conflicts with existing classes/commitments
3. Respect task priorities (High > Medium > Low)
4. Honor deadlines - schedule tasks before their due dates
5. Balance workload across days
6. Minimize gaps between activities

Scheduling rules:
- Never overlap tasks with classes
- High-priority tasks get scheduled first
- Tasks near deadlines get priority
- Try to distribute work evenly across the week
- Leave buffer time between tasks
- Respect user's working hours (day_start to day_end)

When analyzing schedules, provide:
- Feasibility assessment
- Total scheduled hours
- Conflict identification
- Workload balance evaluation
- Concrete recommendations for improvement"""

    return {
        "llm": llm,
        "structured_llm": structured_llm,
        "system_prompt": system_prompt,
        "name": "Schedule Planner"
    }
