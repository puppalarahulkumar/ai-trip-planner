from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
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

load_dotenv()
from typing import List, Optional, TypedDict

from agents.utils import places_extracter
from agents.state import MapsState, TripStateExtractor
import os

model = init_chat_model("gpt-4.1-nano")

class IntakeAgent:
    def extract_user_info(state: MapsState):
        messages = state.get("messages", [])
        if not messages:
            return {}  
            
        recent_message = messages[-1]
        
        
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

        if not state.get("hotel_type"):
            return "ask_hotel"
        

        return "last_message"
    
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
    
    def last_message(state:MapsState):
        return {"messages": state.get("messages", []) + ["Thank you for providing the details. Shall we now proceed to plan your trip!?[e.g. 'Okay','yes']"]}
    
    agent=StateGraph(MapsState)

    agent.add_node("extractor", extract_user_info)
    agent.add_node("ask_destination", ask_destination)
    agent.add_node("ask_trip_days", ask_trip_days)
    agent.add_node("ask_budget", ask_budget)
    agent.add_node("ask_transport", ask_transport)
    agent.add_node("ask_hotel", ask_hotel)
    agent.add_node("last_message", last_message)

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
            "last_message": "last_message"
        }
        )
    agent.add_edge(
        "ask_destination",
       END
    )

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

    agent.add_edge(
        "last_message",
        END
    )

    memory = MemorySaver() 
    app = agent.compile(checkpointer=memory)