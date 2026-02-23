"""
Document Analyzer Agent
Handles document ingestion, schedule extraction, and RAG queries
"""

from langchain_google_genai import ChatGoogleGenerativeAI
import os

def create_document_analyzer():
    """
    Creates the document analyzer agent with RAG capabilities.
    
    This agent has three main tools:
    1. Ingest documents
    2. Extract schedule blocks
    3. Answer questions using RAG
    """
    
    # Get API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment")
    
    # Create LLM
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=api_key,
        temperature=0.3,
        max_retries=0,
    )
    
    # System prompt
    system_prompt = """You are a document analysis assistant for TaskScape.
    
Your responsibilities:
1. Ingest and process PDF documents (syllabi, schedules)
2. Extract structured schedule information (class times, locations)
3. Answer questions about documents using RAG

When extracting schedules, look for:
- Course codes (e.g., COE 749, MAT 101)
- Meeting times (e.g., M-W-F 10:00-11:00)
- Locations (e.g., ENG 201)
- Days of the week

Be precise and structured in your responses."""

    return {
        "llm": llm,
        "system_prompt": system_prompt,
        "name": "Document Analyzer"
    }
