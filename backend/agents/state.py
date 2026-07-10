from typing import List, Optional, TypedDict

from pydantic import BaseModel, Field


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
    finalPlanning: list
    hotels: list

class TripStateExtractor(BaseModel):
    """Extracts trip details from the user's conversation."""
    destination: Optional[str] = Field(default=None, description="The city or country the user wants to visit")
    trip_days: Optional[int] = Field(default=None, description="The total number of days for the trip")
    budget: Optional[int] = Field(default=None, description="The total budget in numbers")
    transportation: Optional[str] = Field(default=None, description="Mode of transport (e.g., flight, car, train)")
    hotel_type: Optional[str] = Field(default=None, description="Type of hotel (e.g., luxury, budget, hostel)")