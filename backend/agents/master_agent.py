from dotenv import load_dotenv
import os
from langchain import messages
from langchain.chat_models import init_chat_model
from langchain_openai import ChatOpenAI
from langgraph import graph
from langgraph.checkpoint import memory
from langgraph.graph import END, START, StateGraph
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
import requests
import uuid
from agents.state import *

from typing import List, Optional, TypedDict

from agents.utils import places_extracter
from agents.intake_agent import IntakeAgent
from agents.state import MapsState
from agents.attractionAgent import AttractionAgent
from agents.hotel_agent import HotelAgent

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

model = init_chat_model("gpt-4.1-nano",api_key=OPENAI_API_KEY)


class MapsAgent:

    def intake_agent(state:MapsState):
        intakeAgent=IntakeAgent()
        intake_agent=intakeAgent.app.invoke(state)
        return intake_agent
    
    def attraction_agent(state:MapsState):
        attractionAgent=AttractionAgent()

        return attractionAgent.call_maps(state)

    def hotels_agent(state:MapsState):
        hotelAgent=HotelAgent()
        return hotelAgent.hotels_agent(state)

    def planning_agent(state:MapsState):
        print(f"--- 📝 Generating Final Itinerary for {state.get('destination')} ---")
        
        # 1. Extract everything from the state
        destination = state.get("destination", "Unknown Destination")
        trip_days = state.get("trip_days", 3)
        budget = state.get("budget", 0)
        attractions = state.get("attractions", [])
        hotels = state.get("hotels", [])

        # 2. Format the data so the LLM can read it easily
        # We just extract the names to save tokens and keep the LLM focused
        attraction_names = [place['name'] for place in attractions]
        hotel_names = [hotel['name'] for hotel in hotels]

        # 3. Create the Prompt Template
        system_prompt = """You are an expert, highly organized AI travel planner. 
        Your job is to create a realistic, well-paced day-by-day itinerary for the user.
        
        Trip Details:
        - Destination: {destination}
        - Duration: {trip_days} days
        - Total Budget: ₹{budget}
        
        Available Attractions to include:
        {attractions}
        
        Recommended Hotels to mention:
        {hotels}
        
        Instructions:
        1. Start with a warm, exciting welcome message.
        2. Recommend ONE of the provided hotels as the best base camp.
        3. Create a day-by-day schedule (e.g., Day 1, Day 2). Distribute the provided attractions logically so the user isn't rushed.
        4. Format the output using clear Markdown headings and bullet points.
        5. End with a friendly sign-off wishing them a great trip.
        """

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "Please generate my final itinerary!")
        ])

        # 4. Create the chain and invoke the LLM
        chain = prompt | model # Replace 'llm' with whatever your OpenAI/Chat model variable is named
        
        response = chain.invoke({
            "destination": destination,
            "trip_days": trip_days,
            "budget": budget,
            "attractions": ", ".join(attraction_names),
            "hotels": ", ".join(hotel_names)
        })

        # 5. Update the state to mark planning as complete
        return {
            "finalPlanning": response.content,
            "messages": [("assistant", response.content)]
        }

    def supervisor(state: MapsState):

        if not state.get("hotel_type"):
            return END

        if not state.get("attractions"):
            return "attraction_agent"

        if not state.get("hotels"):
            
            return "hotels_agent"

        if not state.get("finalPlanning"):
            return "planning_agent"

        return END

    agent=StateGraph(MapsState)

    agent.add_node("intake_agent",intake_agent)
    agent.add_node("attraction_agent",attraction_agent)
    agent.add_node("hotels_agent",hotels_agent)
    agent.add_node("planning_agent",planning_agent)
    
    agent.add_edge(START, "intake_agent")
    agent.add_conditional_edges(
        "intake_agent",
        supervisor,
        {
          
           "attraction_agent":"attraction_agent",
           "hotels_agent":"hotels_agent",
           "planning_agent":"planning_agent",
            END: END
        }
        )

    agent.add_edge("attraction_agent",END)
    agent.add_edge("hotels_agent",END)
    agent.add_edge("planning_agent",END)
    memory = MemorySaver() 
    app = agent.compile(checkpointer=memory)