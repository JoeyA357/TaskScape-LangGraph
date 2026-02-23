"""
Simple test to verify the graph works
"""

from graph.workflow import app
from graph.state import TaskScapeState, Task
from datetime import date

def test_basic():
    """Test that the graph can be invoked"""
    print("\n=== Testing Basic Graph ===\n")
    
    # Create initial state
    state = TaskScapeState(
        next_action="end"  # Just end immediately
    )
    
    # Run graph - CHANGED: dict() -> model_dump()
    config = {"configurable": {"thread_id": "test-1"}}
    result = app.invoke(state.model_dump(), config)
    
    print("[OK] Graph executed successfully")
    print(f"Result next_action: {result['next_action']}")


def test_with_task():
    """Test adding a task and building schedule"""
    print("\n=== Testing Schedule Generation ===\n")
    
    # Create state with a task
    state = TaskScapeState(
        tasks=[
            Task(
                id=1,
                title="Study for Exam",
                description="COE749 exam prep",
                duration_min=120,
                deadline=date(2025, 3, 1),
                priority="High",
                task_type="Study",
                prefer_outside=True
            )
        ],
        day_start_str="09:00",
        day_end_str="18:00",
        use_blocked_times=False,
        next_action="build_schedule"
    )
    
    # Run graph - CHANGED: dict() -> model_dump()
    config = {"configurable": {"thread_id": "test-2"}}
    result = app.invoke(state.model_dump(), config)
    
    print("[OK] Schedule generation executed")
    print(f"Schedule generated: {result['schedule_generated']}")
    if result.get('error_message'):
        print(f"Error: {result['error_message']}")
    
    # Show some schedule details
    if result['schedule_generated']:
        schedule = result['weekly_schedule']
        days_with_tasks = schedule.get('days', {})
        total_blocks = sum(len(blocks) for blocks in days_with_tasks.values())
        print(f"Total scheduled blocks: {total_blocks}")


if __name__ == "__main__":
    test_basic()
    test_with_task()
    print("\n=== All Tests Complete ===\n")
