import json

def fetch_mock_hotels(destination: str, max_budget: int):
    """Reads from a local JSON file to return top hotels within budget."""
    
    # Updated to your specific path
    file_path = "agents/tempData/puri_hotel.json"
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            response_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find {file_path}")
        return []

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