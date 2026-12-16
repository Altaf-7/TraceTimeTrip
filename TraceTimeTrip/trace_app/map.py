from urllib.parse import urlencode

GOOGLE_TRAVEL_MODES = {
    "DRIVE": "driving",
    "WALK": "walking",
    "BIKE": "bicycling",
    "TRANSIT": "transit",
}

def generate_google_maps_link(start_loc, itinerary, transport_mode):
    if not itinerary:
        return None

    origin = start_loc.get("address") or f"{start_loc['lat']},{start_loc['lon']}"
    city = itinerary[0].get("city","")

    # Google Maps allows up to 9 waypoints in a single URL
    waypoints = "|".join(
        f"{stop['name']},{city}" for stop in itinerary[:9]
    )

    params = {
        "api" : "1",
        "origin" : origin,
        "destination" : origin, # to create the round-trip loop
        "waypoints" : waypoints,
        "travelmode": GOOGLE_TRAVEL_MODES.get(transport_mode, "driving") 
    }

    return f"https://www.google.com/maps/dir/?{urlencode(params)}"