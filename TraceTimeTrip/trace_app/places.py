import os
from dotenv import load_dotenv 
import requests
from django.core.cache import cache

load_dotenv()

GEOAPIFY_PLACES_API_KEY = os.getenv("GEOAPIFY_PLACES_API_KEY")

def get_nearby_places(lat, lon, categories, radius_meters=5000, limit=10):
    # Creating a clean, reusable cache key
    # Round lat and lon to 3 decimal places (~110 meters) so two users standing on the same block share the same cached result
    cache_key = f"places:{round(lat,3)}:{round(lon,3)}:{categories}:{radius_meters}:{limit}"

    cached_data = cache.get(cache_key)
    if cached_data is not None:
        return cached_data
    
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

    # Save to cache for 24 hours (86400 seconds)
    cache.set(cache_key,places,timeout=86400) 
    return places

# response = get_nearby_places(23.2134357,77.4078974,"tourism.sights,catering.restaurant")