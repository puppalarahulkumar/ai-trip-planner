import requests
from agents.utils.places_extracter import extract_places

from dotenv import load_dotenv
import os

load_dotenv()

MAPS_KEY=os.getenv("MAPS_API_KEY")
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
        
        attractions= extract_places(response)


        return {
        "attractions": attractions
    }        