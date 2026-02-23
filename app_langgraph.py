"""
Complete Streamlit UI for TaskScape LangGraph
Multi-agent scheduling assistant with full functionality
"""
from core.runtime import configure_runtime
from dotenv import load_dotenv
import os
import sys

configure_runtime()
load_dotenv()  # Load environment variables from .env file

import streamlit as st
from graph.workflow import app
from graph.state import TaskScapeState, Task, Place
from datetime import date, time as dt_time, datetime
import uuid


def render_schedule_grid(schedule_data: dict, day_start: dt_time, day_end: dt_time):
    """
    Render schedule as a visual grid/timetable
    """
    import pandas as pd
    
    days = schedule_data.get("days", {})
    
    if not days:
        st.info("No schedule data to display")
        return
    
    # Create columns for each day with data
    sorted_days = sorted(days.keys())
    days_with_blocks = [d for d in sorted_days if days[d]]
    
    if not days_with_blocks:
        st.info("No scheduled blocks this week")
        return
    
    st.markdown("### 📊 Weekly Schedule")
    
    # Show each day in its own section
    for day_key in days_with_blocks:
        blocks = days[day_key]
        
        # Parse date for nice display
        try:
            day_date = datetime.strptime(day_key, "%Y-%m-%d")
            day_name = day_date.strftime("%A")
            day_display = day_date.strftime("%A, %B %d, %Y")
        except:
            day_name = day_key
            day_display = day_key
        
        # Create expandable day section
        with st.expander(f"**{day_display}** — {len(blocks)} blocks", expanded=True):
            # Sort blocks by start time
            sorted_blocks = sorted(
                blocks,
                key=lambda b: str(b.get("start_time", "00:00"))
            )
            
            # Display each block
            for block in sorted_blocks:
                block_type = block.get("type", "Task")
                task_name = block.get("task", "Unknown")
                time_str = block.get("time", "")
                priority = block.get("priority", "Medium")
                duration = block.get("duration_min", 0)
                
                # Choose emoji and color
                if block_type == "Class":
                    emoji = "🎓"
                    border_color = "#2196F3"
                    bg_color = "#E3F2FD"
                elif priority == "High":
                    emoji = "🔴"
                    border_color = "#F44336"
                    bg_color = "#FFEBEE"
                elif priority == "Medium":
                    emoji = "🟡"
                    border_color = "#FF9800"
                    bg_color = "#FFF3E0"
                else:
                    emoji = "🟢"
                    border_color = "#4CAF50"
                    bg_color = "#E8F5E9"
                
                # Display as colored block
                st.markdown(
                    f"""
                    <div style="
                        background-color: {bg_color};
                        padding: 12px;
                        margin: 8px 0;
                        border-radius: 8px;
                        border-left: 5px solid {border_color};
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    ">
                        <div style="font-size: 18px; font-weight: bold; color: #333;">
                            {emoji} {task_name}
                        </div>
                        <div style="font-size: 14px; color: #666; margin-top: 4px;">
                            ⏰ {time_str} • ⏱️ {duration} minutes • 📌 {block_type} • Priority: {priority}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            
            # Show day summary
            total_mins = sum(b.get("duration_min", 0) for b in sorted_blocks)
            st.caption(f"Total scheduled time: {total_mins // 60}h {total_mins % 60}m")

def render_weekly_grid_schedule(schedule_data: dict, day_start: dt_time, day_end: dt_time):
    """
    Render schedule as a weekly calendar grid (like the old UI)
    """
    days = schedule_data.get("days", {})
    
    if not days:
        st.info("No schedule data to display")
        return
    
    # Get sorted days
    sorted_days = sorted(days.keys())
    days_with_blocks = [d for d in sorted_days if days[d]]
    
    if not days_with_blocks:
        st.info("No scheduled blocks this week")
        return
    
    st.markdown("### 📅 Weekly Schedule Grid")
    
    # Create time slots (every 30 minutes)
    start_hour = day_start.hour
    end_hour = day_end.hour
    time_slots = []
    for hour in range(start_hour, end_hour + 1):
        time_slots.append(f"{hour:02d}:00")
        if hour < end_hour:
            time_slots.append(f"{hour:02d}:30")
    
    # Create column layout for days
    day_names = []
    for day_key in days_with_blocks[:7]:  # Max 7 days
        try:
            day_date = datetime.strptime(day_key, "%Y-%m-%d")
            day_names.append((day_key, day_date.strftime("%A\n%m/%d")))
        except:
            day_names.append((day_key, day_key))
    
    # Display grid
    cols = st.columns([0.8] + [1.2] * len(day_names))
    
    # Header row
    cols[0].markdown("**Time**")
    for idx, (_, day_display) in enumerate(day_names):
        cols[idx + 1].markdown(f"**{day_display}**")
    
    st.markdown("---")
    
    # For each day, organize blocks by time
    day_blocks_dict = {}
    for day_key, _ in day_names:
        blocks = days[day_key]
        day_blocks_dict[day_key] = {}
        
        for block in blocks:
            start_time_str = block.get("time", "").split("-")[0] if "-" in block.get("time", "") else ""
            if start_time_str:
                day_blocks_dict[day_key][start_time_str.strip()] = block
    
    # Display rows for each time slot
    for time_slot in time_slots:
        cols = st.columns([0.8] + [1.2] * len(day_names))
        
        # Time column
        cols[0].markdown(f"`{time_slot}`")
        
        # Each day column
        for idx, (day_key, _) in enumerate(day_names):
            cell_blocks = []
            
            # Find blocks that start at or contain this time
            for block_time, block in day_blocks_dict[day_key].items():
                if time_slot in block_time or block_time.startswith(time_slot[:2]):
                    cell_blocks.append(block)
            
            if cell_blocks:
                for block in cell_blocks:
                    block_type = block.get("type", "Task")
                    task_name = block.get("task", "")
                    priority = block.get("priority", "Medium")
                    time_range = block.get("time", "")
                    
                    # Color based on type
                    if block_type == "Class":
                        color = "#E3F2FD"
                        border = "#2196F3"
                        emoji = "🎓"
                    elif priority == "High":
                        color = "#FFEBEE"
                        border = "#F44336"
                        emoji = "🔴"
                    elif priority == "Medium":
                        color = "#FFF3E0"
                        border = "#FF9800"
                        emoji = "🟡"
                    else:
                        color = "#E8F5E9"
                        border = "#4CAF50"
                        emoji = "🟢"
                    
                    cols[idx + 1].markdown(
                        f"""
                        <div style="
                            background-color: {color};
                            padding: 6px;
                            margin: 2px 0;
                            border-radius: 4px;
                            border-left: 3px solid {border};
                            font-size: 11px;
                        ">
                            <b>{emoji} {task_name}</b><br>
                            <span style="font-size: 9px;">{time_range}</span><br>
                            <i style="font-size: 9px;">{block_type}</i>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            else:
                cols[idx + 1].markdown("")
        
        if time_slot.endswith(":30"):
            st.markdown("<hr style='margin: 5px 0; opacity: 0.3;'>", unsafe_allow_html=True)



def render_legacy_style_schedule_grid(schedule_data: dict, day_start: dt_time, day_end: dt_time):
    """Render schedule using the old continuous weekly grid style."""
    import datetime as dt
    import html

    days = schedule_data.get("days", {})
    if not days:
        st.info("No schedule data available.")
        return

    start_min = day_start.hour * 60 + day_start.minute
    end_min = day_end.hour * 60 + day_end.minute
    if end_min <= start_min:
        st.warning("Day end time must be after day start time.")
        return

    week_start_raw = schedule_data.get("week_start")
    try:
        week_start = dt.datetime.strptime(str(week_start_raw), "%Y-%m-%d").date()
    except Exception:
        today = dt.date.today()
        week_start = today - dt.timedelta(days=today.weekday())

    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    slot_labels = []
    cur = start_min
    while cur <= end_min:
        slot_labels.append(f"{cur // 60:02d}:{cur % 60:02d}")
        cur += 60

    slot_height_px = 56

    course_palette = [
        "#dcefff", "#ffcfef", "#dbc7ff", "#b2f2d5", "#fbccc5",
        "#d5dfb6", "#c19cc8", "#f3e5f5", "#dcf5ff", "#c4f8ff",
    ]
    class_courses = []
    for day_blocks in days.values():
        for block in day_blocks:
            if block.get("type") == "Class":
                title = block.get("task", "")
                if title and title not in class_courses:
                    class_courses.append(title)
    course_colors = {
        course: course_palette[i % len(course_palette)]
        for i, course in enumerate(class_courses)
    }

    def _parse_time(value):
        if value is None:
            return None
        if isinstance(value, dt.time):
            return value
        if isinstance(value, str):
            value = value.strip()
            for fmt in ("%H:%M", "%H:%M:%S"):
                try:
                    return dt.datetime.strptime(value, fmt).time()
                except Exception:
                    continue
        return None

    def _minutes(value: dt.time) -> int:
        return value.hour * 60 + value.minute

    st.markdown(
        f"""
    <style>
    .schedule-wrapper {{
        background-color: #151515;
        border-radius: 8px;
        border: 2px solid #444;
        padding: 10px;
        margin-top: 10px;
        color: #e0e0e0;
        font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        overflow-x: auto;
    }}

    .schedule-header-row {{
        display: grid;
        grid-template-columns: 80px repeat(7, minmax(140px, 1fr));
        margin-bottom: 6px;
    }}

    .schedule-header-cell {{
        background-color: #2b2b2b;
        padding: 10px 6px;
        border-right: 1px solid #444;
        text-align: center;
        font-weight: 600;
        font-size: 13px;
    }}

    .schedule-header-cell small {{
        display: block;
        color: #999;
        font-size: 11px;
        font-weight: 400;
        margin-top: 2px;
    }}

    .schedule-body {{
        display: grid;
        grid-template-columns: 80px 1fr;
    }}

    .time-column {{
        display: flex;
        flex-direction: column;
    }}

    .time-slot-label {{
        height: {slot_height_px}px;
        border-top: 1px solid #333;
        border-right: 1px solid #444;
        font-size: 11px;
        color: #aaa;
        display: flex;
        justify-content: center;
        align-items: flex-start;
        padding-top: 6px;
        box-sizing: border-box;
    }}

    .days-container {{
        display: grid;
        grid-template-columns: repeat(7, minmax(140px, 1fr));
        border-left: 1px solid #444;
    }}

    .day-column {{
        position: relative;
        height: {slot_height_px * max(1, len(slot_labels) - 1)}px;
        border-left: 1px solid #444;
        border-right: 1px solid #444;
        background:
            repeating-linear-gradient(
                to bottom,
                #202020 0,
                #202020 1px,
                #161616 1px,
                #161616 {slot_height_px}px
            );
    }}

    .task-block {{
        position: absolute;
        left: 6px;
        right: 6px;
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
        border-radius: 4px;
        padding: 6px 8px;
        font-size: 11px;
        line-height: 1.4;
        box-shadow: 0 2px 4px rgba(0,0,0,0.4);
        overflow: hidden;
        box-sizing: border-box;
    }}

    .task-block.priority-High {{
        background-color: #ffcdd2;
        border-left-color: #f44336;
    }}
    .task-block.priority-Medium {{
        background-color: #ffe0b2;
        border-left-color: #ff9800;
    }}
    .task-block.priority-Low {{
        background-color: #c8e6c9;
        border-left-color: #4caf50;
    }}

    .task-title {{
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 2px;
        font-size: 12px;
    }}
    .task-time {{
        font-size: 10px;
        color: #424242;
        font-weight: 500;
    }}
    .task-type {{
        font-size: 10px;
        color: #666;
        font-style: italic;
        margin-top: 2px;
    }}
    </style>
    """,
        unsafe_allow_html=True,
    )

    html_parts = ['<div class="schedule-wrapper">']
    html_parts.append('<div class="schedule-header-row">')
    html_parts.append('<div class="schedule-header-cell">Time</div>')

    for offset, day_name in enumerate(day_names):
        day_date = week_start + dt.timedelta(days=offset)
        html_parts.append(
            f'<div class="schedule-header-cell">{day_name}<small>{day_date.strftime("%m/%d")}</small></div>'
        )
    html_parts.append("</div>")

    html_parts.append('<div class="schedule-body">')
    html_parts.append('<div class="time-column">')
    for label in slot_labels[:-1]:
        html_parts.append(f'<div class="time-slot-label">{label}</div>')
    html_parts.append("</div>")

    html_parts.append('<div class="days-container">')

    for offset in range(7):
        day_date = week_start + dt.timedelta(days=offset)
        day_key = str(day_date)
        blocks = days.get(day_key, [])

        html_parts.append('<div class="day-column">')

        for block in blocks:
            start_t = _parse_time(block.get("start_time"))
            end_t = _parse_time(block.get("end_time"))

            if not start_t or not end_t:
                try:
                    start_raw, end_raw = str(block.get("time", "")).split("-")
                    start_t = _parse_time(start_raw)
                    end_t = _parse_time(end_raw)
                except Exception:
                    continue

            if not start_t or not end_t:
                continue

            block_start = max(_minutes(start_t), start_min)
            block_end = min(_minutes(end_t), end_min)
            if block_end <= block_start:
                continue

            top_px = (block_start - start_min) / 60 * slot_height_px
            height_px = max(26, (block_end - block_start) / 60 * slot_height_px)

            priority = str(block.get("priority", "Medium"))
            if priority not in {"High", "Medium", "Low"}:
                priority = "Medium"

            title = html.escape(str(block.get("task", "")))
            time_range = html.escape(str(block.get("time", "")))
            block_type = html.escape(str(block.get("type", "")))

            style = f"top:{top_px:.1f}px;height:{height_px:.1f}px;"
            if block.get("type") == "Class":
                class_color = course_colors.get(block.get("task", ""), "#e3f2fd")
                style += f"background-color:{class_color};border-left-color:{class_color};"

            html_parts.append(
                f'<div class="task-block priority-{priority}" style="{style}">'
                f'<div class="task-title">{title}</div>'
                f'<div class="task-time">{time_range}</div>'
                f'<div class="task-type">{block_type}</div>'
                "</div>"
            )

        html_parts.append("</div>")

    html_parts.append("</div>")
    html_parts.append("</div>")
    html_parts.append("</div>")

    st.markdown("\n".join(html_parts), unsafe_allow_html=True)

st.set_page_config(
    page_title="TaskScape LangGraph 🧭",
    page_icon="🧭",
    layout="wide"
)

# ============= SESSION STATE INITIALIZATION =============

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "langgraph_state" not in st.session_state:
    st.session_state.langgraph_state = None

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "day_start" not in st.session_state:
    st.session_state.day_start = dt_time(8, 0)

if "day_end" not in st.session_state:
    st.session_state.day_end = dt_time(22, 0)

if "user_location" not in st.session_state:
    st.session_state.user_location = ""

if "search_radius" not in st.session_state:
    st.session_state.search_radius = 2.0


# ============= HELPER FUNCTIONS =============

def run_workflow(state_updates: dict, action: str):
    """
    Execute the LangGraph workflow with given state updates and action.
    
    Args:
        state_updates: Dictionary of state fields to update
        action: The next_action to set (e.g., 'build_schedule', 'suggest_places')
    
    Returns:
        Updated TaskScapeState
    """
    # Get or create current state
    if st.session_state.langgraph_state:
        current = TaskScapeState(**st.session_state.langgraph_state)
    else:
        current = TaskScapeState()
    
    # Apply updates
    for key, value in state_updates.items():
        setattr(current, key, value)
    
    # Set action
    current.next_action = action
    
    # Run graph
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    
    try:
        result = app.invoke(current.model_dump(), config)
        st.session_state.langgraph_state = result
        return TaskScapeState(**result)
    except Exception as e:
        st.error(f"Workflow error: {str(e)}")
        return current


def get_current_state() -> TaskScapeState:
    """Get current state or create new one"""
    if st.session_state.langgraph_state:
        return TaskScapeState(**st.session_state.langgraph_state)
    return TaskScapeState()


# ============= SIDEBAR =============

with st.sidebar:
    st.title("TaskScape AI 🧭")
    st.markdown("**Multi-Agent Scheduling Assistant**")
    st.markdown("Powered by LangGraph")
    
    st.markdown("---")
    
    st.subheader("⚙️ Day Settings")
    day_start_input = st.time_input(
        "Day starts at",
        value=st.session_state.day_start,
        key="day_start_input"
    )
    day_end_input = st.time_input(
        "Day ends at",
        value=st.session_state.day_end,
        key="day_end_input"
    )
    
    # Update session state
    st.session_state.day_start = day_start_input
    st.session_state.day_end = day_end_input
    
    st.markdown("---")
    
    st.subheader("📊 System Status")
    current_state = get_current_state()
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Tasks", len(current_state.tasks))
        st.metric("Docs Ingested", "✅" if current_state.documents_ingested else "❌")
    with col2:
        st.metric("Schedule Built", "✅" if current_state.schedule_generated else "❌")
        st.metric("Doc Chunks", current_state.num_chunks)
    
    st.markdown("---")
    st.caption("LangGraph Multi-Agent System")
    st.caption(f"Thread ID: {st.session_state.thread_id[:8]}...")


# ============= MAIN TABS =============

tab1, tab2, tab3 = st.tabs(["📅 Planner & Tasks", "📄 Documents & RAG", "📍 Study Places"])


# ============= TAB 1: PLANNER & TASKS =============

with tab1:
    st.header("📅 Task Planner")
    
    col_form, col_list = st.columns([1, 1])
    
    # Left column: Add task form
    with col_form:
        st.subheader("Add New Task")
        
        with st.form("task_form", clear_on_submit=True):
            title = st.text_input("Task Title", placeholder="e.g., Study for ML Exam")
            description = st.text_area("Description (optional)", height=80)
            
            col_dur, col_pri = st.columns(2)
            with col_dur:
                duration_min = st.number_input(
                    "Duration (minutes)",
                    min_value=15,
                    max_value=480,
                    value=60,
                    step=15
                )
            with col_pri:
                priority = st.selectbox("Priority", ["Low", "Medium", "High"], index=1)
            
            col_type, col_pref = st.columns(2)
            with col_type:
                task_type = st.selectbox(
                    "Task Type",
                    ["Study", "Project", "Admin", "Meeting", "Other"]
                )
            with col_pref:
                prefer_outside = st.checkbox("Prefer outside location?", value=False)
            
            deadline = st.date_input(
                "Deadline (optional)",
                value=None,
                min_value=date.today()
            )
            
            submitted = st.form_submit_button("➕ Add Task", use_container_width=True)
        
        if submitted and title.strip():
            # Get current tasks
            current_state = get_current_state()
            current_tasks = list(current_state.tasks)
            
            # Create new task
            new_task = Task(
                id=len(current_tasks) + 1,
                title=title.strip(),
                description=description.strip(),
                duration_min=int(duration_min),
                deadline=deadline,
                priority=priority,
                task_type=task_type,
                prefer_outside=prefer_outside,
                completed=False
            )
            
            current_tasks.append(new_task)
            
            # Update state
            run_workflow({"tasks": current_tasks}, "end")
            
            st.success(f"✅ Added task: {title}")
            st.rerun()
        elif submitted:
            st.warning("Task title is required")
    
    # Right column: Task list
    with col_list:
        st.subheader("Current Tasks")
        
        current_state = get_current_state()
        
        if not current_state.tasks:
            st.info("No tasks yet. Add one on the left! 👈")
        else:
            tasks_to_remove = []
            
            for idx, task in enumerate(current_state.tasks):
                with st.expander(
                    f"**{task.title}** ({task.priority} priority)",
                    expanded=False
                ):
                    st.markdown(f"**Type:** {task.task_type}")
                    st.markdown(f"**Duration:** {task.duration_min} minutes")
                    
                    if task.deadline:
                        st.markdown(f"**Deadline:** {task.deadline}")
                    
                    if task.description:
                        st.markdown(f"**Notes:** {task.description}")
                    
                    st.markdown(f"**Prefer outside:** {'Yes ☕' if task.prefer_outside else 'No 🏠'}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("✅ Complete", key=f"complete_{task.id}"):
                            tasks_to_remove.append(idx)
                    with col2:
                        if st.button("🗑️ Delete", key=f"delete_{task.id}"):
                            tasks_to_remove.append(idx)
            
            # Remove completed/deleted tasks
            if tasks_to_remove:
                updated_tasks = [
                    t for i, t in enumerate(current_state.tasks)
                    if i not in tasks_to_remove
                ]
                run_workflow({"tasks": updated_tasks}, "end")
                st.success("Task(s) removed!")
                st.rerun()
    
    # Schedule section
    st.markdown("---")
    st.header("🗓️ Weekly Schedule")
    
    current_state = get_current_state()
    
    # Schedule options
    col_options, col_button = st.columns([2, 1])
    
    with col_options:
        use_blocked_times = st.checkbox(
            "⏰ Avoid class/schedule times",
            value=False,
            disabled=not current_state.schedule_blocks_extracted,
            help="Requires ingested schedule document"
        )
        
        if use_blocked_times and not current_state.schedule_blocks_extracted:
            st.warning("⚠️ No schedule found. Upload a schedule in the Documents tab first.")
    
    with col_button:
        if st.button("🔄 Generate Schedule", use_container_width=True, type="primary"):
            if not current_state.tasks:
                st.warning("Add some tasks first!")
            else:
                with st.spinner("🤖 Schedule Planner Agent working..."):
                    result = run_workflow(
                        {
                            "day_start_str": st.session_state.day_start.strftime("%H:%M"),
                            "day_end_str": st.session_state.day_end.strftime("%H:%M"),
                            "use_blocked_times": use_blocked_times
                        },
                        "build_schedule"
                    )
                    
                    if result.schedule_generated:
                        st.success("✅ Schedule generated successfully!")
                        st.rerun()
                    else:
                        st.error(f"❌ Error: {result.error_message}")
    
    # Display schedule
    if current_state.schedule_generated and current_state.weekly_schedule:
        st.markdown("---")
        st.subheader("🗓️ Weekly Schedule")
        
        schedule = current_state.weekly_schedule
        days = schedule.get("days", {})
        
        # Week info
        week_start = schedule.get("week_start", "")
        week_end = schedule.get("week_end", "")
        if week_start and week_end:
            st.caption(f"📅 Week: {week_start} to {week_end}")
        
        render_legacy_style_schedule_grid(schedule, st.session_state.day_start, st.session_state.day_end)

    # Edit schedule section
        st.markdown("---")
        with st.expander("Edit Schedule", expanded=False):
            import copy

            st.subheader("Move Or Reschedule A Task")

            def _parse_time_value(value):
                if isinstance(value, dt_time):
                    return value
                if isinstance(value, str):
                    value = value.strip()
                    for fmt in ("%H:%M", "%H:%M:%S"):
                        try:
                            return datetime.strptime(value, fmt).time()
                        except Exception:
                            continue
                return None

            def _minutes(t: dt_time) -> int:
                return t.hour * 60 + t.minute

            def _duration_from_block(block: dict) -> int:
                duration = block.get("duration_min")
                if isinstance(duration, int) and duration > 0:
                    return duration
                s = _parse_time_value(block.get("start_time"))
                e = _parse_time_value(block.get("end_time"))
                if s and e:
                    return max(1, _minutes(e) - _minutes(s))
                time_range = block.get("time", "")
                if isinstance(time_range, str) and "-" in time_range:
                    start_raw, end_raw = [part.strip() for part in time_range.split("-", 1)]
                    s = _parse_time_value(start_raw)
                    e = _parse_time_value(end_raw)
                    if s and e:
                        return max(1, _minutes(e) - _minutes(s))
                return 60

            days = schedule.get("days", {})
            all_scheduled_tasks = []
            for day_key, blocks in days.items():
                for block_idx, block in enumerate(blocks):
                    if block.get("type") == "Class":
                        continue
                    all_scheduled_tasks.append(
                        {
                            "task": block.get("task", "Task"),
                            "current_day": day_key,
                            "time": block.get("time", ""),
                            "duration": _duration_from_block(block),
                            "block_idx": block_idx,
                        }
                    )

            if not all_scheduled_tasks:
                st.info("No editable task blocks found (only classes).")
            else:
                col1, col2, col3 = st.columns(3)

                with col1:
                    task_labels = [
                        f"{t['task']} ({t['current_day']}) - {t['time']}"
                        for t in all_scheduled_tasks
                    ]
                    selected_task_label = st.selectbox("Task block", task_labels)
                    selected_idx = task_labels.index(selected_task_label)
                    selected_task_data = all_scheduled_tasks[selected_idx]

                with col2:
                    available_days = sorted(days.keys())
                    new_day = st.selectbox(
                        "New day",
                        available_days,
                        index=available_days.index(selected_task_data["current_day"]),
                    )

                default_start = _parse_time_value(
                    selected_task_data["time"].split("-", 1)[0].strip()
                    if "-" in selected_task_data["time"]
                    else None
                ) or st.session_state.day_start

                with col3:
                    new_start = st.time_input("New start", value=default_start, key="edit_new_start_time")

                duration_min = int(selected_task_data["duration"])
                end_minutes = _minutes(new_start) + duration_min
                if end_minutes > (23 * 60 + 59):
                    end_minutes = 23 * 60 + 59
                new_end = dt_time(hour=end_minutes // 60, minute=end_minutes % 60)
                st.caption(
                    f"Duration: {duration_min} min -> New slot: {new_start.strftime('%H:%M')}-{new_end.strftime('%H:%M')}"
                )

                if st.button("Apply Task Move", type="primary"):
                    day_start_min = _minutes(st.session_state.day_start)
                    day_end_min = _minutes(st.session_state.day_end)
                    if _minutes(new_start) < day_start_min or _minutes(new_end) > day_end_min:
                        st.error(
                            f"New slot must be within day bounds {st.session_state.day_start.strftime('%H:%M')}-{st.session_state.day_end.strftime('%H:%M')}."
                        )
                    else:
                        updated_schedule = copy.deepcopy(schedule)
                        src_day = selected_task_data["current_day"]
                        src_idx = selected_task_data["block_idx"]
                        src_blocks = updated_schedule.get("days", {}).get(src_day, [])

                        if src_idx >= len(src_blocks):
                            st.error("Selected task block is no longer valid. Please try again.")
                        else:
                            block = copy.deepcopy(src_blocks[src_idx])
                            new_time_str = f"{new_start.strftime('%H:%M')}-{new_end.strftime('%H:%M')}"
                            block["start_time"] = new_start.strftime("%H:%M")
                            block["end_time"] = new_end.strftime("%H:%M")
                            block["time"] = new_time_str
                            block["duration_min"] = duration_min

                            conflict = None
                            target_blocks = updated_schedule.get("days", {}).setdefault(new_day, [])
                            for idx, existing in enumerate(target_blocks):
                                if new_day == src_day and idx == src_idx:
                                    continue
                                existing_start = _parse_time_value(existing.get("start_time"))
                                existing_end = _parse_time_value(existing.get("end_time"))
                                if not existing_start or not existing_end:
                                    continue
                                if _minutes(new_start) < _minutes(existing_end) and _minutes(new_end) > _minutes(existing_start):
                                    conflict = existing
                                    break

                            if conflict:
                                st.error(
                                    f"Time conflict with '{conflict.get('task', 'Unknown')}' ({conflict.get('time', '')})."
                                )
                            else:
                                updated_schedule["days"][src_day].pop(src_idx)
                                updated_schedule["days"].setdefault(new_day, []).append(block)
                                updated_schedule["days"][new_day].sort(
                                    key=lambda b: _parse_time_value(b.get("start_time")) or dt_time(0, 0)
                                )

                                run_workflow(
                                    {
                                        "weekly_schedule": updated_schedule,
                                        "schedule_generated": True,
                                    },
                                    "end",
                                )
                                st.success("Task updated in schedule grid.")
                                st.rerun()

# ============= TAB 2: DOCUMENTS & RAG =============

with tab2:
    st.header("📄 Document Management & RAG")
    
    current_state = get_current_state()
    
    # Document upload section
    st.subheader("📤 Upload Documents")

    uploaded_files = st.file_uploader(
        "Upload syllabi, schedules, or other course documents (PDF)",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload PDFs to extract schedules and enable Q&A"
    )

    if st.button("📥 Ingest Documents", type="primary", disabled=not uploaded_files):
        if uploaded_files:
            with st.spinner("🤖 Document Analyzer Agent processing..."):
                # Save uploaded files temporarily
                temp_dir = "temp_uploads"
                os.makedirs(temp_dir, exist_ok=True)
            
                file_paths = []
                for uploaded_file in uploaded_files:
                    # FIX: uploaded_file is a UploadedFile object, not a string
                    file_path = os.path.join(temp_dir, uploaded_file.name)
                
                    # Write the file
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                
                    file_paths.append(file_path)
            
                # Run ingestion
                result = run_workflow(
                    {"uploaded_file_paths": file_paths},
                    "ingest_docs"
                )
            
                if result.documents_ingested:
                    st.success(f"✅ Ingested {result.num_chunks} document chunks!")
                
                    if result.schedule_blocks_extracted:
                        num_days = len(result.schedule_blocks_extracted)
                        total_blocks = sum(
                            len(blocks)
                            for blocks in result.schedule_blocks_extracted.values()
                        )
                        st.success(
                            f"📅 Extracted {total_blocks} schedule blocks "
                            f"across {num_days} days"
                        )
                
                    # Clean up temp files
                    import shutil
                    if os.path.exists(temp_dir):
                        shutil.rmtree(temp_dir)
                
                    st.rerun()
                else:
                    st.error(f"❌ Error: {result.error_message}")
    
    # Show ingestion status
    if current_state.documents_ingested:
        st.success(f"✅ Documents ingested ({current_state.num_chunks} chunks)")
        
        if current_state.schedule_blocks_extracted:
            with st.expander("📅 View Extracted Schedule Blocks"):
                for day, blocks in current_state.schedule_blocks_extracted.items():
                    st.markdown(f"**{day.capitalize()}:**")
                    for block in blocks:
                        course = block.get("course", "Unknown")
                        time_range = f"{block.get('start_time', '')} - {block.get('end_time', '')}"
                        location = block.get("location", "")
                        st.markdown(f"- {course}: {time_range} @ {location}")
    
    st.markdown("---")
    
    # RAG Q&A section
    st.subheader("💬 Ask Questions About Your Documents")
    
    if not current_state.documents_ingested:
        st.info("📤 Upload and ingest documents first to enable Q&A")
    else:
        question = st.text_input(
            "Your question:",
            placeholder="e.g., What classes do I have on Monday? When is my COE749 exam?"
        )
        
        if st.button("🔍 Ask", type="primary", disabled=not question):
            if question:
                with st.spinner("🤖 Document Analyzer searching..."):
                    result = run_workflow(
                        {"current_question": question},
                        "answer_question"
                    )
                    
                    if result.rag_answer:
                        st.markdown("### 💡 Answer:")
                        st.markdown(result.rag_answer)
        
        # Show last answer if exists
        if current_state.rag_answer and current_state.current_question:
            with st.expander("📝 Last Q&A", expanded=False):
                st.markdown(f"**Q:** {current_state.current_question}")
                st.markdown(f"**A:** {current_state.rag_answer}")


# ============= TAB 3: STUDY PLACES =============

with tab3:
    st.header("📍 Study Place Suggestions")
    
    current_state = get_current_state()
    
    if not current_state.tasks:
        st.info("📅 Add tasks in the Planner tab first")
    else:
        # Location input
        st.subheader("📍 Your Location")
        
        # Try to import geolocation
        try:
            from streamlit_geolocation import streamlit_geolocation
            
            col_geo, col_loc = st.columns([1, 2])
            
            with col_geo:
                st.markdown("**Current location:**")
                location_data = streamlit_geolocation()
                
                if location_data and location_data.get("latitude"):
                    st.success("📍 Location detected!")
                    st.caption(f"Lat: {location_data['latitude']:.4f}")
                    st.caption(f"Lon: {location_data['longitude']:.4f}")
                    
                    # Store in state
                    current_state_updated = run_workflow({
                        "current_lat": location_data['latitude'],
                        "current_lon": location_data['longitude']
                    }, "end")
            
            with col_loc:
                user_location = st.text_input(
                    "Or enter manually",
                    value=st.session_state.user_location,
                    placeholder="e.g., LAU Beirut, Hamra..."
                )
                st.session_state.user_location = user_location
        
        except ImportError:
            st.warning("⚠️ Geolocation library not available. Please enter location manually.")
            user_location = st.text_input(
                "Enter your location",
                value=st.session_state.user_location,
                placeholder="e.g., LAU Beirut, Hamra, Downtown..."
            )
            st.session_state.user_location = user_location
        
        # Search radius
        search_radius = st.slider(
            "Search radius (km)",
            min_value=0.5,
            max_value=10.0,
            value=st.session_state.search_radius,
            step=0.5
        )
        st.session_state.search_radius = search_radius
        
        st.markdown("---")
        
        # Task selection
        st.subheader("🎯 Select Task")
        
        task_options = {
            f"{task.id}: {task.title} ({task.task_type})": task.id
            for task in current_state.tasks
        }
        
        selected_label = st.selectbox(
            "Which task do you need a place for?",
            options=list(task_options.keys())
        )
        
        selected_task_id = task_options[selected_label]
        selected_task = next(
            (t for t in current_state.tasks if t.id == selected_task_id),
            None
        )
        
        if selected_task:
            st.info(
                f"**{selected_task.title}** — "
                f"{selected_task.duration_min} min, "
                f"{selected_task.task_type}, "
                f"{'☕ Prefers outside' if selected_task.prefer_outside else '🏠 Indoor OK'}"
            )
        
# Search button - allow if either location text OR coordinates
        has_location = bool(user_location) or (
            current_state.current_lat is not None and 
            current_state.current_lon is not None
        )
        
        # Don't disable button, just check inside
        if st.button("🔍 Find Places", type="primary"):
            if not has_location:
                st.warning("⚠️ Please enter a location or enable geolocation")
            else:
                with st.spinner("🤖 Location Advisor Agent searching..."):
                    result = run_workflow(
                        {
                            "selected_task_id": selected_task_id,
                            "user_location": user_location if user_location else "",
                            "search_radius_km": search_radius,
                            "current_lat": current_state.current_lat,
                            "current_lon": current_state.current_lon
                        },
                        "suggest_places"
                    )
                    
                    if result.suggested_places:
                        st.success(f"✅ Found {len(result.suggested_places)} places!")
                        st.rerun()
                    elif result.error_message:
                        st.error(f"❌ {result.error_message}")
                        
                        # Show helpful hints
                        if "GOOGLE_MAPS_API_KEY" in result.error_message:
                            st.info("""
                            **How to fix:**
                            1. Make sure you have a `.env` file in your project root
                            2. Add this line to `.env`: `GOOGLE_MAPS_API_KEY=your_actual_key_here`
                            3. Restart the Streamlit app
                            4. Get an API key at: https://console.cloud.google.com/
                            """)
                    else:
                        st.warning("No work-friendly places found. Try increasing search radius.")
        
        # Display suggested places
        if current_state.suggested_places:
            st.markdown("---")
            st.subheader("🏢 Suggested Places")
            
            for i, place in enumerate(current_state.suggested_places):
                with st.container():
                    col_info, col_map = st.columns([3, 1])
                    
                    with col_info:
                        st.markdown(f"### {i+1}. {place.name}")
                        st.markdown(f"📏 **Distance:** {place.distance_km:.2f} km away")
                        st.markdown(f"✨ **Best for:** {place.best_for}")
                        if place.notes:
                            st.markdown(f"📝 **Notes:** {place.notes}")
                    
                    with col_map:
                        # Google Maps link
                        maps_url = f"https://www.google.com/maps/search/?api=1&query={place.lat},{place.lon}"
                        st.link_button("🗺️ View", maps_url, use_container_width=True)
                    
                    st.markdown("---")
# ============= FOOTER =============

st.markdown("---")
st.caption(
    "TaskScape AI — Multi-Agent System powered by LangGraph | "
)
