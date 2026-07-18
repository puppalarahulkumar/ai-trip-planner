from agents.state import MapsState
from agents.utils.fetch_hotels import fetch_mock_hotels

class HotelAgent:
    def hotels_agent(self,state: MapsState):

        destination = state.get("destination", "your destination")
        
        try:
            budget = int(state.get("budget", 0))
            tripDays=int(state.get("trip_days",0))
        except ValueError:
            budget = 0
            
        max_budget = budget // tripDays

        print(f"--- MOCK API: Finding hotels for {destination} under ₹{max_budget} ---")

        # 2. Call the utility function to do the heavy lifting
        top_5_hotels = fetch_mock_hotels(state,destination, max_budget)
        print(f"hotels: {top_5_hotels}")
        # 3. Format the final output message
        if not top_5_hotels:
            reply = f"I couldn't find any hotels in {destination} strictly under your budget of ₹{max_budget}. Would you like to adjust your budget?"
        else:
            reply = f"Here are the top-rated accommodations that fit your budget of ₹{max_budget}:\n\n"
            for idx, hotel in enumerate(top_5_hotels, start=1):
                reply += (
                    f"{idx}. **{hotel['name']}**\n"
                    f"💰 ₹{hotel['price']} per night\n"
                    f"⭐ {hotel['rating']} ({hotel['reviews']:,} reviews)\n"
                    f"🔗 [View and Book Here]({hotel['link']})\n\n"
                )
                
            reply += "Do any of these look like a good spot to set up your laptop and code while enjoying the new culture, or should we move on to final planning?"

        # 4. Update the LangGraph State
        return {
            "hotels": top_5_hotels,
            "messages": [("assistant", reply)]
        }