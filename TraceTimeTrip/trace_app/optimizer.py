from datetime import datetime, timedelta
from .routing import estimate_travel_mins

def _route_distance(start_loc, stops, return_to_start=True):
    total_mins = 0
    curr_lat, curr_lon = start_loc['lat'], start_loc['lon']

    for s in stops:
        total_mins += estimate_travel_mins(curr_lat, curr_lon, s['lat'], s['lon'])
        curr_lat, curr_lon = s['lat'], s['lon']
    if return_to_start:
        total_mins += estimate_travel_mins(curr_lat, curr_lon, start_loc['lat'], start_loc['lon'])
    return total_mins


def untangle_stops(start_loc, stops, return_to_start=True):
    if len(stops)<3:
        return stops
    best = stops[:]
    improved = True

    while improved:
        improved = False
        for i in range(len(stops)-1):
            if best[i]["category"]=="Dining":
                continue

            for j in range(i+1, len(stops)):
                # Lock Dining stops in their exact index so lunch/dinner never move
                if best[j]["category"]=="Dining":
                    break
                
                # Reverse the segment between i and j to untangle crossings
                candidate = best[:i] + best[i:j+1][::-1] + best[j+1:]
                if _route_distance(start_loc, candidate, return_to_start) < _route_distance(start_loc, best, return_to_start):
                    best = candidate
                    improved = True

        return best


def recalculate_times(body, stops):
    start_loc = body['start_location']
    start_time_str = body["start_time"]
    transport_mode = body["transport_mode"]

    current_time = datetime.strptime(start_time_str, "%I:%M %p")
    curr_lat, curr_lon = start_loc['lat'], start_loc['lon']

    for stop in stops:
        travel = estimate_travel_mins(curr_lat,curr_lon,stop['lat'],stop['lon'],transport_mode)
        arrival = current_time + timedelta(minutes=travel)
        departure = arrival + timedelta(minutes=stop['dwell_mins'])

        stop["travel_mins"] = travel
        stop["arrival_time"] = arrival.strftime("%I:%M %p")
        stop["departure_time"] = departure.strftime("%I:%M %p")

        current_time = departure
        curr_lat, curr_lon = stop['lat'], stop['lon']

    return stops