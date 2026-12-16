import os
from dotenv import load_dotenv 
import requests
from django.core.cache import cache

load_dotenv()

GEOAPIFY_PLACES_API_KEY = os.getenv("GEOAPIFY_PLACES_API_KEY")

BAD_SUBCATEGORIES = {
    "tourism.sights.memorial",
    "tourism.sights.wayside_shrine",
    "tourism.sights.boundary_stone",
}

def calculate_quality_score(props):
    score = 0
    if props.get("wiki_and_media"):
        score += 5
    if props.get("website"):
        score += 3
    if props.get("opening_hours"):
        score += 2
    if props.get("contact"):
        score += 1
    if props.get("brand_details"):
        score += 1
    return score

def get_nearby_places(lat, lon, categories, radius_meters=5000, limit=50):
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
        name = props.get("name","").strip()
        cats = set(props.get("categories",[]))

        if not name or len(name) < 4 or name[0].isdigit():
            continue

        if cats & BAD_SUBCATEGORIES:
            continue

        score = calculate_quality_score(props)

        places.append({
            "name" : name,
            "city" : props.get("city", ""),
            "address" : props.get("formatted"),
            "lat" : props.get("lat"),
            "lon" : props.get("lon"),
            "categories" : list(cats),
            "quality_score" : score,
        })

    good_places = [p for p in places if p["quality_score"]>0]

    # Save to cache for 24 hours (86400 seconds)
    if not good_places:
        cache.set(cache_key,good_places,timeout=86400)
        return good_places
    else:
        cache.set(cache_key,places,timeout=86400)
        return places

# response = get_nearby_places(23.2134357,77.4078974,"tourism.sights,catering.restaurant")