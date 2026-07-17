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


class AttractionAgent:

    def call_maps(self,state: MapsState):
        from agents.utils.call_maps import call_maps
        return call_maps(state)


    def top_attraction_llm_call(self,state: MapsState):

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
    
    