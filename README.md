# TaskScape LangGraph

TaskScape is a multi-agent academic assistant built with LangGraph.  
It supports:
- document ingestion + RAG Q&A
- weekly schedule generation with class-time blocking
- location recommendations for tasks

## Requirements
- Python 3.11+ (tested on 3.13)
- Google API key (Gemini)
- Google Maps API key (Places/Geocoding)

## Setup
```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

Create `.env` from `.env.example`:
```bash
copy .env.example .env
```

Fill in:
- `GOOGLE_API_KEY`
- `GOOGLE_MAPS_API_KEY`

Optional overrides:
- `TASKSCAPE_CHAT_MODEL`
- `TASKSCAPE_EMBEDDING_MODEL`

## Run
```bash
streamlit run app_langgraph.py
```

## Project Structure
```text
agents/               Agent factories (LLM + SOM setup)
graph/                LangGraph state, nodes, workflow
tools/                Tool layer for docs, schedule, locations
core/                 Runtime config (logging/noise control)
legacy/               Reused legacy modules (scheduler/RAG/location)
app_langgraph.py      Streamlit UI
SUBMISSION_CHECKLIST.md  Guideline coverage mapping
```

## Guideline Alignment
See `SUBMISSION_CHECKLIST.md` for direct mapping to:
- multi-agent design
- differentiated tools
- Pydantic state
- MemorySaver checkpointing
- structured output mode
- conditional routing
