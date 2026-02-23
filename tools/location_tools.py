"""
Tools for location suggestions
These wrap your old location_module.py functions
"""
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file
from langchain_core.tools import tool
from typing import Dict, Any, List
import os

@tool
def suggest_places_tool(
    task_dict: Dict[str, Any],
    user_location: str,
    radius_km: float
) -> Dict[str, Any]:
    """
    Suggest places for a task based on location name.
    
    Args:
        task_dict: Task dictionary with type and preferences
        user_location: Location as text
        radius_km: Search radius in kilometers
        
    Returns:
        Dict with list of suggested places
    """
    try:
        # Check if Google Maps API key exists
        if not os.getenv("GOOGLE_MAPS_API_KEY"):
            return {
                "success": False,
                "places": [],
                "message": "GOOGLE_MAPS_API_KEY not found. Please add it to your .env file."
            }
        
        from legacy.location_module import suggest_places_for_task
        
        places = suggest_places_for_task(
            task=task_dict,
            user_location=user_location,
            radius_km=radius_km
        )
        
        # Validate places have required fields
        valid_places = []
        for place in places:
            if isinstance(place, dict) and "lat" in place and "lon" in place:
                valid_places.append(place)
        
        return {
            "success": True,
            "places": valid_places,
            "message": f"Found {len(valid_places)} places"
        }
    except Exception as e:
        return {
            "success": False,
            "places": [],
            "message": f"Error finding places: {str(e)}"
        }


@tool
def suggest_places_coords_tool(
    task_dict: Dict[str, Any],
    lat: float,
    lon: float,
    radius_km: float
) -> Dict[str, Any]:
    """
    Suggest places - returns ALL places, filtering done by LLM agent.
    """
    try:
        if not os.getenv("GOOGLE_MAPS_API_KEY"):
            return {
                "success": False,
                "places": [],
                "message": "GOOGLE_MAPS_API_KEY not found. Please add it to your .env file."
            }
        
        from legacy.location_module import suggest_places_for_task_with_coords
        
        places = suggest_places_for_task_with_coords(
            task=task_dict,
            lat=lat,
            lon=lon,
            radius_km=radius_km
        )
        
        # Just validate structure, no filtering
        valid_places = []
        for place in places:
            if isinstance(place, dict) and "lat" in place and "lon" in place:
                valid_places.append(place)
        
        return {
            "success": True,
            "places": valid_places,
            "message": f"Found {len(valid_places)} places"
        }
    except Exception as e:
        return {
            "success": False,
            "places": [],
            "message": f"Error: {str(e)}"
        }

@tool
def geocode_tool(location: str) -> Dict[str, Any]:
    """
    Convert location name to coordinates.
    
    Args:
        location: Location as text
        
    Returns:
        Dict with lat/lon coordinates
    """
    try:
        from legacy.location_module import _geocode_location
        
        lat, lon = _geocode_location(location)
        
        return {
            "success": True,
            "lat": lat,
            "lon": lon,
            "message": "Location geocoded successfully"
        }
    except Exception as e:
        return {
            "success": False,
            "lat": None,
            "lon": None,
            "message": f"Error geocoding: {str(e)}"
        }
