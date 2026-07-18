import json
import serpapi
from datetime import datetime,timedelta
from dotenv import load_dotenv
import os
from agents.state import MapsState

SERPAPI_KEY=os.getenv("SERPAPI_KEY")

def fetch_mock_hotels(state:MapsState,destination: str, max_budget: int):
    """Reads from a local JSON file to return top hotels within budget."""
    
    
    current_time = datetime.now()
    future_date=current_time+timedelta(2)
    checkOutDate=future_date+timedelta(int(state.get("trip_days")))
    
    client = serpapi.Client(api_key=SERPAPI_KEY)
    results=client.search({
    "engine": "google_hotels",
    "q": destination,
    "hl": "en",
    "gl": "in",
    "check_in_date": "2026-07-18",
    "check_out_date": "2026-07-24",
    "currency": "INR",
    "sort_by": "3"
    })

    response_data = dict(results)

    raw_hotels = response_data.get("properties", [])
    filtered_hotels = []

    for hotel in raw_hotels:
        rate_info = hotel.get("rate_per_night", {})
        price = rate_info.get("extracted_lowest", 0) 
        
        if max_budget and price > max_budget:
            continue
            
        filtered_hotels.append({
            "name": hotel.get("name", "Unknown Hotel"),
            "price": price,
            "rating": hotel.get("overall_rating", 0),
            "reviews": hotel.get("reviews", 0),
            "link": hotel.get("link", "#")
        })

    # Sort the surviving hotels by Rating (highest first)
    sorted_hotels = sorted(
        filtered_hotels, 
        key=lambda x: (x["rating"], x["reviews"]), 
        reverse=True
    )
    
    # Return only the top 5
    return sorted_hotels[:5]