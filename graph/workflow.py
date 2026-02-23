"""
LangGraph workflow definition
This ties everything together
"""
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from graph.state import TaskScapeState
from graph.nodes import (
    router_node,
    document_analyzer_node,
    schedule_planner_node,
    location_advisor_node
)

# ============= CONDITIONAL EDGE FUNCTION =============

def route_to_agent(state: TaskScapeState) -> str:
    """
    Determines which agent to route to based on next_action.
    This is the CONDITIONAL EDGE required by the project.
    
    Returns one of:
    - "document_analyzer"
    - "schedule_planner"
    - "location_advisor"
    - "end"
    """
    action = state.next_action
    
    print(f"[ROUTING] Action is: {action}")
    
    # Document operations
    if action in ["ingest_docs", "answer_question", "extract_schedule"]:
        return "document_analyzer"
    
    # Schedule generation
    elif action == "build_schedule":
        # If we need blocked times but don't have them, go to doc analyzer first
        if state.use_blocked_times and not state.schedule_blocks_extracted:
            print("[ROUTING] Need to extract schedule first")
            return "document_analyzer"
        return "schedule_planner"
    
    # Location suggestions
    elif action == "suggest_places":
        return "location_advisor"
    
    # End
    else:
        return "end"


# ============= BUILD THE GRAPH =============

def create_workflow():
    """
    Creates the complete LangGraph workflow.
    """
    print("Creating LangGraph workflow...")
    
    # Create the graph
    workflow = StateGraph(TaskScapeState)
    
    # Add nodes
    workflow.add_node("router", router_node)
    workflow.add_node("document_analyzer", document_analyzer_node)
    workflow.add_node("schedule_planner", schedule_planner_node)
    workflow.add_node("location_advisor", location_advisor_node)
    
    # Set entry point
    workflow.set_entry_point("router")
    
    # Add conditional edges from router
    workflow.add_conditional_edges(
        "router",
        route_to_agent,
        {
            "document_analyzer": "document_analyzer",
            "schedule_planner": "schedule_planner",
            "location_advisor": "location_advisor",
            "end": END
        }
    )
    
    # Each agent goes back to router (for multi-step workflows)
    workflow.add_edge("document_analyzer", "router")
    workflow.add_edge("schedule_planner", "router")
    workflow.add_edge("location_advisor", "router")
    
    print("Workflow created successfully")
    return workflow


# ============= COMPILE WITH CHECKPOINTING =============

# Create the workflow
workflow = create_workflow()

# Compile with MemorySaver (required by project)
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)

print("[OK] LangGraph app compiled with MemorySaver checkpointing")
