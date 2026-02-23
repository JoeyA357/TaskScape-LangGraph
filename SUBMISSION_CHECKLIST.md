
## A) Multi-Agent LangGraph (minimum 3 agents)
- `graph/workflow.py` defines and wires 4 nodes:
  - `router`
  - `document_analyzer`
  - `schedule_planner`
  - `location_advisor`
- Distinct responsibilities are implemented in `graph/nodes.py`.

## B) Different toolsets for different agents
- Document Analyzer tools (`tools/document_tools.py`):
  - `ingest_documents_tool`
  - `extract_schedule_blocks_tool`
  - `rag_query_tool`
- Schedule Planner tools (`tools/schedule_tools.py`):
  - `build_schedule_tool`
  - `check_conflicts_tool`
- Location Advisor tools (`tools/location_tools.py`):
  - `geocode_tool`
  - `suggest_places_tool`
  - `suggest_places_coords_tool`

## C) State + Checkpointing (MemorySaver)
- Pydantic state model: `graph/state.py` (`TaskScapeState` and nested models).
- Checkpointer: `MemorySaver` in `graph/workflow.py` during `workflow.compile(...)`.
- State is updated across nodes and persisted per thread id.

## D) Structured Output Mode (SOM) with Pydantic
- Pydantic schema for SOM:
  - `PlaceRelevance` in `agents/location_advisor.py`
  - `ScheduleAnalysis` in `agents/schedule_planner.py`
- Active SOM usage:
  - `graph/nodes.py` uses `create_location_advisor()["structured_llm"]` to parse structured place relevance.

## E) State design: non-string and optional fields
- Implemented in `graph/state.py`:
  - `List[Task]`, `Dict[str, List[Dict[str, Any]]]`, `bool`, `float`, etc.
  - `Optional[str]`, `Optional[int]`, `Optional[float]` fields for incremental population.

## F) Conditional control flow (at least one conditional edge)
- Implemented in `graph/workflow.py`:
  - `route_to_agent(state)` is used with `add_conditional_edges(...)`.

## G) Streamlit optional
- Streamlit UI is provided in `app_langgraph.py` for demonstration.
- Requirement allows any interface, so this is compliant.

## Submission notes
- Demo the conditional branch by running at least two actions (e.g., `ingest_docs`, then `build_schedule`, then `suggest_places`).
- Show state mutation logs in terminal (already printed by router/nodes).
- Keep submission focused on `graph/`, `tools/`, `agents/`, `legacy/`, and `app_langgraph.py`.
