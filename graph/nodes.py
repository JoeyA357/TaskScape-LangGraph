"""
Node functions for LangGraph
Each node represents one step in the workflow
"""

from graph.state import TaskScapeState, Place
from tools.document_tools import ingest_documents_tool, extract_schedule_blocks_tool, rag_query_tool
from tools.schedule_tools import build_schedule_tool
from tools.location_tools import suggest_places_tool, suggest_places_coords_tool, geocode_tool
from typing import Dict, Any

# ============= ROUTER NODE =============

def router_node(state: TaskScapeState) -> TaskScapeState:
    """
    Router determines what happens next based on next_action.
    This is the entry point and decision maker.
    
    Reads: next_action
    Writes: (passes through, might set error_message)
    """
    print(f"[ROUTER] Current action: {state.next_action}")
    
    # Just pass through - routing happens in conditional_edge
    return state


# ============= DOCUMENT ANALYZER NODE =============

def document_analyzer_node(state: TaskScapeState) -> TaskScapeState:
    """
    Handles document ingestion, schedule extraction, and RAG queries.
    
    Reads: uploaded_file_paths, current_question, documents_ingested
    Writes: num_chunks, schedule_blocks_extracted, rag_answer, documents_ingested, next_action
    """
    print("[DOCUMENT_ANALYZER] Starting...")
    
    # Case 1: Ingest documents
    if state.next_action == "ingest_docs" and state.uploaded_file_paths:
        print(f"[DOCUMENT_ANALYZER] Ingesting {len(state.uploaded_file_paths)} files...")
        
        result = ingest_documents_tool.invoke({"file_paths": state.uploaded_file_paths})
        
        if result["success"]:
            state.documents_ingested = True
            state.num_chunks = result["num_chunks"]
            
            # Try to extract schedules
            extract_result = extract_schedule_blocks_tool.invoke({})
            if extract_result["success"]:
                state.schedule_blocks_extracted = extract_result["schedule_blocks"]
                print(f"[DOCUMENT_ANALYZER] Extracted blocks for {len(state.schedule_blocks_extracted)} days")
        else:
            state.error_message = result["message"]
        
        state.next_action = "end"  # Done with this action
    
    # Case 2: Answer question
    elif state.next_action == "answer_question" and state.current_question:
        print(f"[DOCUMENT_ANALYZER] Answering: {state.current_question}")
        
        if not state.documents_ingested:
            state.rag_answer = "Please ingest documents first before asking questions."
        else:
            result = rag_query_tool.invoke({"question": state.current_question})
            state.rag_answer = result["answer"]
        
        state.next_action = "end"  # Done with this action
    
    print("[DOCUMENT_ANALYZER] Complete")
    return state


# ============= SCHEDULE PLANNER NODE =============

def schedule_planner_node(state: TaskScapeState) -> TaskScapeState:
    """
    Generates weekly schedules considering constraints.
    
    Reads: tasks, day_start_str, day_end_str, use_blocked_times, schedule_blocks_extracted
    Writes: weekly_schedule, schedule_generated, next_action
    """
    print("[SCHEDULE_PLANNER] Starting...")
    
    if not state.tasks:
        state.error_message = "No tasks to schedule"
        state.next_action = "end"
        return state
    
    # Check if we need blocked times but don't have them
    if state.use_blocked_times and not state.schedule_blocks_extracted:
        print("[SCHEDULE_PLANNER] Need schedule blocks, routing to document analyzer")
        state.next_action = "extract_schedule"
        return state
    
    # Build the schedule
    print(f"[SCHEDULE_PLANNER] Building schedule for {len(state.tasks)} tasks...")
    
    # Convert tasks to dict format
    tasks_dict = [t.model_dump() for t in state.tasks]
    
    result = build_schedule_tool.invoke({
        "tasks": tasks_dict,
        "day_start": state.day_start_str,
        "day_end": state.day_end_str,
        "use_blocked_times": state.use_blocked_times,
        "schedule_blocks": state.schedule_blocks_extracted
    })
    
    if result["success"]:
        state.weekly_schedule = result["schedule"]
        state.schedule_generated = True
        print("[SCHEDULE_PLANNER] Schedule generated successfully")
    else:
        state.error_message = result["message"]
    
    state.next_action = "end"  # Done
    
    print("[SCHEDULE_PLANNER] Complete")
    return state


# ============= LOCATION ADVISOR NODE =============

def location_advisor_node(state: TaskScapeState) -> TaskScapeState:
    """
    Suggests study locations with intelligent LLM-based filtering.
    """
    print("[LOCATION_ADVISOR] Starting...")
    
    # Find the selected task
    if state.selected_task_id is None:
        state.error_message = "No task selected"
        state.next_action = "end"
        return state
    
    task = next((t for t in state.tasks if t.id == state.selected_task_id), None)
    if not task:
        state.error_message = f"Task {state.selected_task_id} not found"
        state.next_action = "end"
        return state
    
    print(f"[LOCATION_ADVISOR] Finding places for task: {task.title}")
    
    # Get raw places from Google Maps
    task_dict = task.model_dump()
    
    if state.current_lat is not None and state.current_lon is not None:
        result = suggest_places_coords_tool.invoke({
            "task_dict": task_dict,
            "lat": state.current_lat,
            "lon": state.current_lon,
            "radius_km": state.search_radius_km
        })
    elif state.user_location:
        geocode_result = geocode_tool.invoke({"location": state.user_location})
        
        if geocode_result["success"]:
            state.current_lat = geocode_result["lat"]
            state.current_lon = geocode_result["lon"]
            
            result = suggest_places_coords_tool.invoke({
                "task_dict": task_dict,
                "lat": state.current_lat,
                "lon": state.current_lon,
                "radius_km": state.search_radius_km
            })
        else:
            state.error_message = geocode_result.get("message", "Could not geocode")
            state.next_action = "end"
            return state
    else:
        state.error_message = "No location provided"
        state.next_action = "end"
        return state
    
    # Smart filtering using LLM (only if we have places)
    if result.get("success") and result.get("places"):
        from agents.location_advisor import create_location_advisor
        
        advisor = create_location_advisor()
        structured_llm = advisor["structured_llm"]
        
        filtered_places = []
        llm_filtering_enabled = True
        for place_dict in result["places"]:
            if "lat" in place_dict and "lon" in place_dict:
                # Use LLM to assess suitability, with graceful fallback if unavailable
                if llm_filtering_enabled:
                    try:
                        assessment_prompt = f"""
Task: {task.task_type} task for {task.duration_min} minutes
Place: {place_dict.get('name', 'Unknown')}
Best for: {place_dict.get('best_for', 'N/A')}

Is this place suitable for this task? Consider:
- Can someone reasonably work/study here?
- Is it a work-appropriate environment?
- Would it have seating, WiFi, reasonable noise level?
"""

                        assessment = structured_llm.invoke(assessment_prompt)

                        # Only include if suitable and score >= 5
                        if assessment.is_suitable and assessment.suitability_score >= 5.0:
                            # Enhance notes with reason
                            place_dict["notes"] = f"{place_dict.get('notes', '')} {assessment.reason}".strip()
                            place_dict.setdefault("distance_km", 0.0)
                            place_dict.setdefault("best_for", "General use")

                            filtered_places.append(Place(**place_dict))
                            print(f"[LOCATION_ADVISOR] [OK] {place_dict['name']} - Score: {assessment.suitability_score}")
                        else:
                            print(f"[LOCATION_ADVISOR] [SKIP] {place_dict['name']} - Not suitable: {assessment.reason}")
                        continue
                    except Exception as e:
                        llm_filtering_enabled = False
                        print(f"[LOCATION_ADVISOR] LLM filtering unavailable, falling back: {e}")

                place_dict.setdefault("distance_km", 0.0)
                place_dict.setdefault("best_for", "General use")
                place_dict.setdefault("notes", "")
                filtered_places.append(Place(**place_dict))
        state.suggested_places = filtered_places
        print(f"[LOCATION_ADVISOR] Found {len(filtered_places)} suitable places")
    else:
        state.error_message = result.get("message", "No places found")
    
    state.next_action = "end"
    print("[LOCATION_ADVISOR] Complete")
    return state
