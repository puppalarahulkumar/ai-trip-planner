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
from agents.state import *

from typing import List, Optional, TypedDict

from agents.utils import places_extracter
from agents.intake_agent import IntakeAgent
from agents.state import MapsState

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

model = init_chat_model("gpt-4.1-nano",api_key=OPENAI_API_KEY)


class MapsAgent:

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

    def intake_agent(state:MapsState):
        intakeAgent=IntakeAgent()
        intake_agent=intakeAgent.app.invoke(state)
        return intake_agent
    
    def attraction_agent(state:MapsState):
        pass

    def hotels_agent(state:MapsState):
        pass

    def planning_agent(state:MapsState):
        pass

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