"""
Location Advisor Agent
Suggests appropriate study/work locations based on task type
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field
import os

class PlaceRelevance(BaseModel):
    """Structured assessment of place relevance"""
    is_suitable: bool = Field(description="Is this place suitable for the task?")
    reason: str = Field(description="Why it is or isn't suitable")
    suitability_score: float = Field(description="Score from 0-10")


def create_location_advisor():
    """
    Creates the location advisor agent with intelligent filtering.
    """
    
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment")
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=api_key,
        temperature=0.4,
        max_retries=0,
    )
    
    # Create structured LLM for place filtering
    structured_llm = llm.with_structured_output(PlaceRelevance)
    
    system_prompt = """You are an intelligent location advisor for TaskScape.

Your job is to evaluate if places are suitable for work/study tasks.

SUITABLE places for work/study:
- Cafés and coffee shops (with WiFi and seating)
- Libraries (public, university)
- Co-working spaces
- Quiet restaurants during off-peak hours
- University study spaces
- Bookstores with seating areas
- Hotel lobbies with work areas

NOT SUITABLE:
- Gyms, yoga studios, fitness centers
- Clothing stores, boutiques, retail shops
- Salons, spas, beauty services
- Bars, nightclubs, loud venues
- Grocery stores, markets
- Medical facilities
- Pure entertainment venues

When evaluating a place:
1. Consider the task type (Study, Project, Meeting, etc.)
2. Think about noise levels, seating, WiFi availability
3. Consider if people typically work there
4. Give a suitability score 0-10

Be practical and helpful!"""

    return {
        "llm": llm,
        "structured_llm": structured_llm,
        "system_prompt": system_prompt,
        "name": "Location Advisor"
    }
