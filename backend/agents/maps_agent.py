from dotenv import load_dotenv
import os
from langgraph.graph import END, START, StateGraph
import requests

from typing import List, TypedDict

from agents.utils import places_extracter

load_dotenv()

MAPS_KEY=os.getenv("MAPS_API_KEY")



class Attraction(TypedDict):
    name: str
    rating:float
    reviews:int
    address:str
    latitude:float
    longitude:float

class MapsState(TypedDict):

    destination: str
    attractions:List[Attraction]

    trip_days: int | None
    budget: int | None
    transportation: str | None
    hotel_type: str | None

    messages: list

class MapsAgent:

    def call_maps(state):

        url = "https://places.googleapis.com/v1/places:searchText"

        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": MAPS_KEY,
            "X-Goog-FieldMask": (
                "places.displayName,"
                "places.rating,"
                "places.userRatingCount,"
                "places.formattedAddress,"
                "places.location"
            )
        }

        data = {
            "textQuery": f"top attractions in {state['destination']}"
        }

        response = requests.post(
            url,
            headers=headers,
            json=data
        )
        
        attractions= places_extracter.extract_places(response)
        

        return {
        "attractions": attractions
    }

    agent=StateGraph(MapsState)

    # def llm_call(state: MapsState) -> MapsState:
    #     # This function can be used to call a language model if needed
    #     # For now, it just returns the state unchanged
        
    agent.add_node("maps",call_maps)

    agent.add_edge(START,"maps")
    agent.add_edge("maps",END)

    app=agent.compile()
