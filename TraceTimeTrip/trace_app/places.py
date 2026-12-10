import os
from dotenv import load_dotenv 
import requests

load_dotenv()

GEOAPIFY_PLACES_API_KEY = os.getenv("GEOAPIFY_PLACES_API_KEY")

def get_nearby_places(lat, lon, categories, radius_meters=5000, limit=10):
    url = "https://api.geoapify.com/v2/places"

    params = {
        "categories" : categories,
        "filter" : f"circle:{lon},{lat},{radius_meters}",
        "limit" : limit,
        "apiKey" : GEOAPIFY_PLACES_API_KEY,
    }

    response = requests.get(url, params=params,timeout=10)
    response.raise_for_status() # Raises an error if the request fails

    data = response.json()

    places = []
    for item in data.get("features",[]):
        props = item.get("properties",{})
        if props.get("name"): # Skip unnamed places
            places.append({
                "name" : props.get("name"),
                "address" : props.get("formatted"),
                "lat" : props.get("lat"),
                "lon" : props.get("lon"),
                "categories" : props.get("categories",[]),
            })

    return places

# response = get_nearby_places(23.2134357,77.4078974,"tourism.sights,catering.restaurant")