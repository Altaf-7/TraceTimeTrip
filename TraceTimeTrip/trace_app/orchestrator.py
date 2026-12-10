from .analyze_intrests import get_candidate_spots

def orchestrate(body):
    candidate_spots = get_candidate_spots(body)
    return candidate_spots