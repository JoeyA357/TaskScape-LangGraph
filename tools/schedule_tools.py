"""
Tools for schedule planning
These wrap your old scheduler_module.py functions
"""

from langchain_core.tools import tool
from typing import List, Dict, Any
import os
import json

@tool
def build_schedule_tool(
    tasks: List[Dict[str, Any]],
    day_start: str,
    day_end: str,
    use_blocked_times: bool,
    schedule_blocks: Dict[str, List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Build a weekly schedule for tasks.
    
    Args:
        tasks: List of task dictionaries
        day_start: Start time as "HH:MM"
        day_end: End time as "HH:MM"
        use_blocked_times: Whether to avoid blocked times
        schedule_blocks: Optional blocked time slots
        
    Returns:
        Dict with generated schedule
    """
    try:
        from legacy.scheduler_module import (
            build_schedule,
            parse_time_str,
            DATA_DIR,
            SCHEDULE_BLOCKS_FILE,
        )
        
        # Convert time strings to time objects
        start_time = parse_time_str(day_start)
        end_time = parse_time_str(day_end)

        # Keep scheduler's blocked-time source in sync with LangGraph state.
        # The old scheduler reads from rag_data/schedule_blocks.json.
        if use_blocked_times:
            os.makedirs(DATA_DIR, exist_ok=True)
            with open(SCHEDULE_BLOCKS_FILE, "w", encoding="utf-8") as f:
                json.dump(schedule_blocks or {}, f, indent=2)
        
        # Build schedule
        schedule = build_schedule(
            tasks=tasks,
            day_start=start_time,
            day_end=end_time,
            use_blocked_times=use_blocked_times
        )
        
        return {
            "success": True,
            "schedule": schedule,
            "message": "Schedule generated successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "schedule": {},
            "message": f"Error building schedule: {str(e)}"
        }


@tool
def check_conflicts_tool(
    day_key: str,
    start_time: str,
    end_time: str,
    schedule_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Check if a time slot conflicts with existing schedule.
    
    Args:
        day_key: Date in YYYY-MM-DD format
        start_time: Start time as "HH:MM"
        end_time: End time as "HH:MM"
        schedule_data: Current schedule
        
    Returns:
        Dict with conflict information
    """
    try:
        from legacy.scheduler_module import check_time_conflict, parse_time_str
        
        start = parse_time_str(start_time)
        end = parse_time_str(end_time)
        
        conflict = check_time_conflict(day_key, start, end, schedule_data, -1)
        
        return {
            "success": True,
            "has_conflict": conflict is not None,
            "conflict": conflict,
            "message": "Conflict check complete"
        }
    except Exception as e:
        return {
            "success": False,
            "has_conflict": False,
            "conflict": None,
            "message": f"Error checking conflicts: {str(e)}"
        }
