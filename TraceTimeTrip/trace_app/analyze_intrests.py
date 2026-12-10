from datetime import datetime, time
from .places import get_nearby_places

distance_in_kms = {
    "Driving" : 15,
    "Biking" : 8,
    "walking" : 5
}

places_by_category_mapping = {
    "Dining" : "catering.restaurant",
    "Shopping_mall" : "commercial.shopping_mall",
    "Sights": "tourism.sights",
    "Wildlife": "entertainment.zoo,national_park,leisure.park",
}


# places_by_category_mapping = {
#     # Food & Drinks
#     "Dining": "catering.restaurant",
#     "Cafes": "catering.cafe,catering.fast_food",
#     "Nightlife": "catering.bar,catering.pub,entertainment.nightclub",

#     # Sightseeing & Culture
#     "Sights": "tourism.sights,tourism.attraction.viewpoint",
#     "History_and_Heritage": "heritage,tourism.sights.memorial,tourism.sights.castle",
#     "Museums_and_Art": "entertainment.museum,entertainment.culture.gallery,entertainment.culture.theatre",
#     "Religious": "religion.place_of_worship",

#     # Nature & Outdoors
#     "Wildlife": "entertainment.zoo,national_park,leisure.park",
#     "Nature": "natural.water,natural.forest,natural.mountain,leisure.park",
#     "Beaches": "beach",

#     # Fun & Leisure
#     "Shopping_mall": "commercial.shopping_mall,commercial.marketplace",
#     "Adventure_and_Fun": "entertainment.theme_park,entertainment.water_park,entertainment.cinema",
#     "Relaxation": "leisure.spa,leisure.park.garden",
# }


limit_each_category = 10

"""
checks if lunch and dinner time is included during the given duration.
example :
    "start_time" =  "09:30 AM", "end_time" = "11:00 PM" 
    return {includes_lunch = True, includes_dinner = True}
"""
def analyze_dining(body):
    includes_lunch, includes_dinner = False, False

    start_time = datetime.strptime(body["start_time"], "%I:%M %p").time()
    end_time = datetime.strptime(body["end_time"], "%I:%M %p").time()

    if end_time <= start_time:
        raise ValueError("end_time must be after start_time")

    if start_time < time(14, 0) and end_time > time(12, 0):
        includes_lunch = True

    if start_time < time(21, 0) and end_time > time(19, 0):
        includes_dinner = True

    return {
        "includes_lunch": includes_lunch,
        "includes_dinner": includes_dinner,
    }


def dining_possible(body):
    meals = analyze_dining(body)
    return meals["includes_lunch"] or meals["includes_dinner"]


def get_candidate_spots(body):
    lat, lon = body["start_location"]["lat"], body["start_location"]["lng"]
    radius_in_meters = distance_in_kms[body["transport_mode"]]*1000

    candidate_spots = {}

    for interest in body["interests"]:
        if interest=="Dining" and dining_possible(body)==False:
            continue
                
        candidate_spots[interest] = get_nearby_places(
            lat=lat,
            lon=lon,
            categories=places_by_category_mapping[interest],
            radius_meters=radius_in_meters,
            limit=limit_each_category
        )

    return candidate_spots
