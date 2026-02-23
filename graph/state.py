"""
State model for TaskScape LangGraph
This defines ALL the data that flows through our multi-agent system
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import date, time as dt_time


class Task(BaseModel):
    """Individual task definition"""
    id: int
    title: str
    description: str = ""
    duration_min: int
    deadline: Optional[date] = None
    priority: str = "Medium"  # Low, Medium, High
    task_type: str = "Other"  # Study, Project, Admin, Meeting, Other
    prefer_outside: bool = False
    completed: bool = False


class ScheduleBlock(BaseModel):
    """A scheduled time block"""
    day: str  
    start_time: str 
    end_time: str 
    task_title: str
    task_type: str
    priority: str
    duration_min: int


class Place(BaseModel):
    """A suggested location"""
    name: str
    distance_km: float
    lat: float
    lon: float
    best_for: str
    notes: str



class TaskScapeState(BaseModel):
    """
    Main state for the TaskScape LangGraph workflow.
    Every agent reads from and writes to this state.
    """
    
    # USER INPUTS
    tasks: List[Task] = Field(default_factory=list, description="List of user tasks")
    user_location: str = Field(default="", description="User's location as text")
    search_radius_km: float = Field(default=2.0, description="Search radius for places")
    day_start_str: str = Field(default="08:00", description="Day start time HH:MM")
    day_end_str: str = Field(default="22:00", description="Day end time HH:MM")
    
    # DOCUMENT STATE
    documents_ingested: bool = Field(default=False, description="Whether docs are loaded")
    num_chunks: int = Field(default=0, description="Number of document chunks ingested")
    schedule_blocks_extracted: Dict[str, List[Dict[str, Any]]] = Field(
        default_factory=dict,
        description="Blocked time slots from schedule: {day: [blocks]}"
    )
    
    # RAG STATE
    current_question: Optional[str] = Field(default=None, description="User's RAG query")
    rag_answer: Optional[str] = Field(default=None, description="Answer from RAG")
    
    # SCHEDULE STATE
    schedule_generated: bool = Field(default=False, description="Whether schedule is built")
    weekly_schedule: Dict[str, Any] = Field(
        default_factory=dict,
        description="Generated schedule with days, week_start, week_end, etc."
    )
    use_blocked_times: bool = Field(default=False, description="Avoid class times")
    
    # LOCATION STATE
    selected_task_id: Optional[int] = Field(default=None, description="Task to find places for")
    suggested_places: List[Place] = Field(default_factory=list, description="Found places")
    current_lat: Optional[float] = Field(default=None, description="User's latitude")
    current_lon: Optional[float] = Field(default=None, description="User's longitude")
    
    # CONTROL FLOW
    next_action: Optional[str] = Field(
        default=None,
        description="Next action to take: 'answer_question', 'build_schedule', 'suggest_places', 'ingest_docs', 'end'"
    )
    error_message: Optional[str] = Field(default=None, description="Error if any")
    
    # FILE PATHS (for document ingestion)
    uploaded_file_paths: List[str] = Field(default_factory=list, description="Paths to uploaded files")


# HELPER FUNCTION

def create_initial_state() -> TaskScapeState:
    """Create a fresh state object"""
    return TaskScapeState()