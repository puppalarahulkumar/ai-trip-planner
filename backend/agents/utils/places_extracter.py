def extract_places(response):
    places = response.json().get("places")
    extracted_places = []
    for place in places:
        extracted_place = {
            "name": place.get("displayName", {}).get("text"),
            "rating": place.get("rating"),
            "reviews": place.get("userRatingCount"),
            "address": place.get("formattedAddress"),
            "latitude": place.get("location", {}).get("latitude"),
            "longitude": place.get("location", {}).get("longitude")
        }
        extracted_places.append(extracted_place)
    return extracted_places