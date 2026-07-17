from typing import Any, Dict, List, Optional, TypedDict

from pydantic import BaseModel, Field


class Attraction(TypedDict):
    name: str
    rating:float
    reviews:int
    address:str
    latitude:float
    longitude:float

class GPSCoordinates(TypedDict, total=False):
    latitude: float
    longitude: float

class RatePerNight(TypedDict, total=False):
    lowest: str
    extracted_lowest: int # Added this based on your earlier filtering logic!

class HotelImage(TypedDict, total=False):
    thumbnail: str

class ReviewBreakdown(TypedDict, total=False):
    name: str
    description: str
    total_mentioned: int
    positive: int
    negative: int

# 2. Define the main Hotel state
class Hotel(TypedDict, total=False):
    type: str
    name: str
    link: str
    gps_coordinates: GPSCoordinates
    rate_per_night: RatePerNight
    total_rate: Dict[str, Any] 
    images: List[HotelImage] 
    reviews_breakdown: List[ReviewBreakdown]
    serpapi_google_hotels_reviews_link: str
    serpapi_google_hotels_photos_link: str


class MapsState(TypedDict):

    destination: str
    attractions:List[Attraction]

    trip_days: int | None
    budget: int | None
    transportation: str | None
    hotel_type: str | None

    messages: list
    finalPlanning: list
    hotels: List[Hotel]

class TripStateExtractor(BaseModel):
    """Extracts trip details from the user's conversation."""
    destination: Optional[str] = Field(default=None, description="The city or country the user wants to visit")
    trip_days: Optional[int] = Field(default=None, description="The total number of days for the trip")
    budget: Optional[int] = Field(default=None, description="The total budget in numbers")
    transportation: Optional[str] = Field(default=None, description="Mode of transport (e.g., flight, car, train)")
    hotel_type: Optional[str] = Field(default=None, description="Type of hotel (e.g., luxury, budget, hostel)")