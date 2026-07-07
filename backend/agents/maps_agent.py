from dotenv import load_dotenv
import os
from langchain import messages
from langchain.chat_models import init_chat_model
from langchain_openai import ChatOpenAI
from langgraph import graph
from langgraph.checkpoint import memory
from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field
import requests
import uuid

from typing import List, Optional, TypedDict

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


class TripStateExtractor(BaseModel):
    """Extracts trip details from the user's conversation."""
    destination: Optional[str] = Field(default=None, description="The city or country the user wants to visit")
    trip_days: Optional[int] = Field(default=None, description="The total number of days for the trip")
    budget: Optional[int] = Field(default=None, description="The total budget in numbers")
    transportation: Optional[str] = Field(default=None, description="Mode of transport (e.g., flight, car, train)")
    hotel_type: Optional[str] = Field(default=None, description="Type of hotel (e.g., luxury, budget, hostel)")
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
            "textQuery": f"top attractions in {state.get("destination")}"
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

        attractions = state.get("attractions", [])

        # 2. Handle the case where no attractions were found
        if not attractions:
            error_response = (
                f"I couldn't find any specific attractions for {state.get('destination', 'that location')}. "
                "Could you try spelling it differently, or pick another destination?"
            )
            return {
                **state,
                "messages": state.get("messages", []) + [error_response]
            }

        response = (
            f"Some popular attractions in "
            f"{state.get("destination"):}\n\n"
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
    
    
    
    def extract_user_info(state: MapsState):
        messages = state.get("messages", [])
        if not messages:
            return {}  
            
        recent_message = messages[-1]
        
        # 1. BULLETPROOF TEXT EXTRACTION
        # Handles LangChain message objects, tuples, or raw strings
        if hasattr(recent_message, 'content'):
            text_to_analyze = recent_message.content
        elif isinstance(recent_message, tuple):
            text_to_analyze = recent_message[1]
        else:
            text_to_analyze = str(recent_message)
            
        # 2. DEBUG PRINT: Verify what the LLM is actually reading
        print(f"\n--- DEBUG: Text sent to Extractor LLM ---")
        print(f"'{text_to_analyze}'\n-----------------------------------------")

        structured_llm = model.with_structured_output(TripStateExtractor)
        
        # 3. STRONGER PROMPT
        extracted_data = structured_llm.invoke(
            f"You are a travel data extraction bot. Read the following message from a user and extract the required travel parameters.\n\n"
            f"User Message: '{text_to_analyze}'\n\n"
            f"If a piece of information is not explicitly mentioned, you MUST return null/None for that field."
        )
        
        state_updates = {}
        if extracted_data.destination: state_updates["destination"] = extracted_data.destination
        if extracted_data.trip_days: state_updates["trip_days"] = extracted_data.trip_days
        if extracted_data.budget: state_updates["budget"] = extracted_data.budget
        if extracted_data.transportation: state_updates["transportation"] = extracted_data.transportation
        if extracted_data.hotel_type: state_updates["hotel_type"] = extracted_data.hotel_type
        
        print(f"Extracted data: {extracted_data}")
        return state_updates


    def supervisor(state: MapsState):

        if not state.get("destination"):
            return "ask_destination"

        if not state.get("trip_days"):
            return "ask_trip_days"

        if not state.get("budget"):
            return "ask_budget"

        if not state.get("transportation"):
            return "ask_transport"

        if not state.get("hotels"):
            return "ask_hotel"
        

        return END
    
    def ask_destination(state: MapsState):

        return {
            "messages": state.get("messages", []) +
            ["Which destination would you like to visit?"]
        }
    
    def ask_trip_days(state: MapsState):

        return {
            "messages": state.get("messages", []) +
            ["How many days are you planning for your trip?"]
        }

    
    def ask_budget(state:MapsState):
        return {
            "messages": state.get("messages", []) +
            ["What is your budget for the trip?"]
        }
    
    def ask_transport(state:MapsState):
        return {
            "messages": state.get("messages", []) +
            ["What mode of transportation do you prefer? (e.g., car, public transport, walking)"]
        }
    
    def ask_hotel(state:MapsState):
        return {
            "messages": state.get("messages", []) +
            ["What type of hotel do you prefer? (e.g., dormitory, budget, luxury, boutique)"]
        }
    
    agent=StateGraph(MapsState)

    agent.add_node("extractor", extract_user_info)
    agent.add_node("ask_destination", ask_destination)
    agent.add_node("ask_trip_days", ask_trip_days)
    agent.add_node("ask_budget", ask_budget)
    agent.add_node("ask_transport", ask_transport)
    agent.add_node("ask_hotel", ask_hotel)
    agent.add_node("attraction_agent", call_maps)
    agent.add_node("top_attraction_llm",top_attraction_llm_call)

    agent.add_edge(START, "extractor")
    agent.add_conditional_edges(
        "extractor",
        supervisor,
        {
            "ask_destination": "ask_destination",
            "ask_trip_days": "ask_trip_days",
            "ask_budget": "ask_budget",
            "ask_transport": "ask_transport",
            "ask_hotel": "ask_hotel",
            END: END
        }
        )

    agent.add_edge(
        "ask_destination",
       END
    )
    # agent.add_edge(
    #     "attraction_agent",
    #    "top_attraction_llm"
    # )

    agent.add_edge("top_attraction_llm",END)

    agent.add_edge(
        "ask_trip_days",
        END
    )

    agent.add_edge(
        "ask_budget",
        END 
    )

    agent.add_edge(
        "ask_transport",
        END
    )

    agent.add_edge(
        "ask_hotel",
        END
    )
    # agent.add_edge("attraction_agent", "top_attraction_llm")
    agent.add_edge("top_attraction_llm", END)



    memory = MemorySaver() 
    app = agent.compile(checkpointer=memory)