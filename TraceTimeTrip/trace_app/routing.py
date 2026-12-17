import math
from datetime import datetime, timedelta, time

DWELL_TIME_IN_MINS = {
    "Dining": 60,
    "Cafes": 35,
    "Shopping_mall": 90,
    "Sights": 45,
    "Wildlife": 90,
    "Nature": 60,
    "Museums_and_Art": 75,
}

SPEED_IN_KMPH = {
    "Driving" : 40.0,
    "Biking" : 20.0,
    "Walking" : 5.0
}


"""
Haversine formula (straight-line distance between two lat/lon points)
multiplied by a small buffer (1.3x for real roads) and divide by an average city speed

https://en.wikipedia.org/wiki/Haversine_formula
"""
def haversine_kilometers(lat1, lon1, lat2, lon2):
    R = 6371 # Earth radius in km
    dlat = math.radians(lat1-lat2)
    dlon = math.radians(lon1-lon2)

    a = (
        math.sin(dlat/2)**2 + 
        math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    )

    return R*2*math.atan2(math.sqrt(a),math.sqrt(1-a))


def estimate_travel_mins(lat1, lon1, lat2, lon2, transport_mode='Driving'):
    straight_km = haversine_kilometers(lat1,lon1,lat2,lon2)
    road_km = straight_km * 1.3  # Rough road-curve adjustment
    speed = SPEED_IN_KMPH.get(transport_mode, 25.0)
    return max(5, round((road_km / speed) * 60))  # Minimum 5 mins


def is_duplicate_spot(spot, visited_spot, distance_thereshold_meter=500):
    name = spot['name'].strip().lower()
    city = spot.get('city',"").strip().lower()
    clean_name = name.replace(city, "").strip() if city else name

    for seen in visited_spot:
        seen_name = seen['name'].strip().lower()
        seen_city = seen.get('city',"").strip().lower()
        clean_seen = seen_name.replace(seen_city,"").strip() if seen_city else seen_name

        if clean_name and clean_name == clean_seen:
            return True

        if clean_name and clean_seen:
            distance_in_meters = haversine_kilometers(spot['lat'],spot['lon'],seen['lat'],seen['lon'])*1000
            if distance_in_meters <= distance_thereshold_meter and (clean_name in clean_seen or clean_seen in clean_name):
                return True

    return False


def build_itinerary(body, candidate_spots):
    start_loc = body["start_location"]
    start_time_str, end_time_str = body["start_time"], body["end_time"]
    transport_mode = body["transport_mode"]

    current_time = datetime.strptime(start_time_str, "%I:%M %p")
    end_time = datetime.strptime(end_time_str, "%I:%M %p")

    current_lat, current_lon = start_loc['lat'], start_loc['lon']
    start_lat, start_lon = current_lat, current_lon

    itinerary = []
    lunch_done, dinner_done = False, False

    categories = [cat for cat, spots in candidate_spots.items() if spots]

    if not categories:
        return itinerary

    cat_index = 0
    failed_attempts = 0

    # stop when we tried every category and nothing fits anymore
    while failed_attempts < len(categories):
        now = current_time.time()
        is_lunch_window = time(12,0) <= now <= time(14,0)
        is_dinner_window = time(19,0) <= now <= time(21,0)

        if "Dining" in categories and ((is_lunch_window and not lunch_done) or (is_dinner_window and not dinner_done)):
            category = "Dining"
        else:
            category = categories[cat_index%len(categories)]
            cat_index += 1

            if category=='Dining':
                failed_attempts += 1
                continue

                
        # filter our any duplicate places that already visited
        available = [p for p in candidate_spots[category] if not is_duplicate_spot(p,itinerary)]
        if not available:
            failed_attempts += 1
            continue

        # Sort by closest to where we currently are
        available.sort(
            key=lambda p: estimate_travel_mins(current_lat, current_lon, p['lat'], p['lon'], transport_mode)
            - (p.get("quality_score", 0) * 5)
        )
        best_spot = available[0]

        travel_to = estimate_travel_mins(current_lat, current_lon, best_spot["lat"], best_spot["lon"], transport_mode)
        dwell = DWELL_TIME_IN_MINS.get(category, 45)
        travel_home = estimate_travel_mins(best_spot["lat"], best_spot["lon"], start_lat, start_lon, transport_mode)

        minutes_left = (end_time - current_time).total_seconds() / 60

        # Check if we can visit this spot AND still make it back before end_time
        if travel_to + dwell + travel_home <= minutes_left:
            arrival = current_time + timedelta(minutes=travel_to)
            departure = arrival + timedelta(minutes=dwell)

            itinerary.append({
                "name": best_spot["name"],
                "category": category,
                "city" : best_spot["city"],
                "address": best_spot["address"],
                "lat": best_spot["lat"],
                "lon": best_spot["lon"],
                "arrival_time": arrival.strftime("%I:%M %p"),
                "departure_time": departure.strftime("%I:%M %p"),
                "travel_mins": travel_to,
                "dwell_mins": dwell,
            })

            if category=='Dining':
                if is_lunch_window:
                    lunch_done = True
                elif is_dinner_window:
                    dinner_done = True

            current_time = departure
            current_lat, current_lon = best_spot["lat"], best_spot["lon"]
            failed_attempts = 0  # Reset since we successfully added a stop
        else:
            failed_attempts += 1

    return itinerary