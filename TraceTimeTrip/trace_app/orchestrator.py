from .analyze_intrests import get_candidate_spots
from .routing import build_itinerary
from .optimizer import untangle_stops, recalculate_times
from .map import generate_google_maps_link

def orchestrate(body):
    candidate_spots = get_candidate_spots(body)
    circular_route = build_itinerary(body,candidate_spots)
    untangle_route = untangle_stops(body["start_location"], circular_route)
    best_circular_route = recalculate_times(body,untangle_route)

    map_link = generate_google_maps_link(
            start_loc=body["start_location"],
            itinerary=best_circular_route,
            transport_mode=body["transport_mode"],
        )

    return {
        "google_map_link" : map_link,
        "itinerary": best_circular_route
    }