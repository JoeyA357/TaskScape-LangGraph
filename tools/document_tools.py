"""
Tools for document analysis and RAG
"""

from langchain_core.tools import tool
from typing import List, Dict, Any
import os

@tool
def ingest_documents_tool(file_paths: List[str]) -> Dict[str, Any]:
    """
    Ingest PDF documents from local file paths.
    """
    try:
        from legacy.rag_module import ingest_documents_from_paths
        
        print(f"[INGEST_TOOL] Received {len(file_paths)} files")
        
        # Make sure files exist
        existing_files = []
        for fp in file_paths:
            if os.path.exists(fp):
                existing_files.append(fp)
                print(f"[INGEST_TOOL] [FOUND]: {fp}")
            else:
                print(f"[INGEST_TOOL] [MISSING]: {fp}")
        
        if not existing_files:
            return {
                "success": False,
                "num_chunks": 0,
                "message": "No files found to ingest"
            }
        
        # Ingest using RAG module path-based adapter
        num_chunks = ingest_documents_from_paths(existing_files)
        
        if num_chunks > 0:
            return {
                "success": True,
                "num_chunks": num_chunks,
                "message": f"Successfully ingested {num_chunks} document chunks"
            }
        else:
            return {
                "success": False,
                "num_chunks": 0,
                "message": "No chunks were created from documents"
            }
        
    except Exception as e:
        import traceback
        print(f"[INGEST_TOOL] Error:")
        print(traceback.format_exc())
        return {
            "success": False,
            "num_chunks": 0,
            "message": f"Error: {str(e)}"
        }


@tool
def extract_schedule_blocks_tool() -> Dict[str, Any]:
    """Extract schedule blocks from ingested documents."""
    try:
        from legacy.rag_module import extract_schedule_blocks
        
        blocks = extract_schedule_blocks()
        
        return {
            "success": True,
            "schedule_blocks": blocks,
            "message": f"Extracted blocks for {len(blocks)} days"
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "schedule_blocks": {},
            "message": f"Error: {str(e)}"
        }


@tool
def rag_query_tool(question: str) -> Dict[str, Any]:
    """Answer questions using RAG."""
    try:
        from legacy.rag_module import answer_question
        
        answer = answer_question(question)
        
        return {
            "success": True,
            "answer": answer,
            "message": "Success"
        }
    except Exception as e:
        return {
            "success": False,
            "answer": "Could not answer that question.",
            "message": f"Error: {str(e)}"
        }
