from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
import requests

from typing import List, TypedDict

from agents.utils import places_extracter

load_dotenv()

MAPS_KEY=os.getenv("MAPS_API_KEY")

model = init_chat_model("gpt-4.1-nano")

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

    

    def top_attraction_llm_call(state: MapsState):

        attractions = state["attractions"]

        response = (
            f"Some popular attractions in "
            f"{state['destination']}:\n\n"
        )

        for i, place in enumerate(attractions, start=1):
            response += (
                f"{i}. {place['name']}\n"
                f"⭐ Rating: {place['rating']} "
                f"({place['reviews']} reviews)\n\n"
            )

        response += "Let's Curate according to your preferences. How many days you are planning?"

        return {
            **state,
            "messages": state.get("messages", []) + [response]
        }


    agent=StateGraph(MapsState)

    agent.add_node("maps",call_maps)
    agent.add_node("top_attraction_llm",top_attraction_llm_call)

    agent.add_edge(START,"maps")
    agent.add_edge("maps","top_attraction_llm")
    agent.add_edge("top_attraction_llm",END)

    app=agent.compile()