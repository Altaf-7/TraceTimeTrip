# TraceTimeTrip (TTT)

A Django-based REST API that builds time-aware, circular trip itineraries around a starting location using nearby points of interest from the Geoapify Places API.

## Overview

Given a starting coordinate, time window (`start_time` to `end_time`), transport mode, and a list of interests, TraceTimeTrip:

1. **Analyzes interests & meal windows** (`trace_app/analyze_intrests.py`): Filters out `Dining` if the trip window does not overlap lunch (`12:00 PM – 02:00 PM`) or dinner (`07:00 PM – 09:00 PM`), and maps each interest to Geoapify place categories.
2. **Fetches candidate places** (`trace_app/places.py`): Queries the Geoapify Places API within a transport-mode-specific radius around `start_location`.
3. **Builds a circular itinerary** (`trace_app/routing.py`): Greedily selects the nearest unvisited spot per category in round-robin order, estimating travel times with a Haversine-based road-distance approximation and ensuring enough time remains to return to the start location before `end_time`.
4. **Untangle circular itinerary and recalculate time durations** (`trace_app/optimizer.py`): reversing intervals of circular itinerary for finding least time duration travel and recaluate travel times with a Haversine-based road-distance approximation begining `start_time`.
5. **Build Google Map's link for circular itinerary** (`trace_app/map.py`): Marks origin and destination along with the waypoints in between and encode it in google maps offical direction link.

## Project Structure

```text
TTT/
├── README.md                       # Readme file
├── input_json.json                 # Sample request payload
├── output_json.json                # Target/planned response schema reference
└── TraceTimeTrip/
    ├── manage.py
    ├── master/
    │   ├── settings.py
    │   ├── middleware.py           # Cache endpoint using LocMemCahce
    │   └── urls.py                 # Mounts /api/v1/trace/
    └── trace_app/
        ├── views.py                # POST /api/v1/trace/ handler
        ├── orchestrator.py         # Coordinates spot discovery, routing & map link
        ├── analyze_intrests.py     # Category mapping, search radius & meal checks
        ├── places.py               # Geoapify Places API client
        ├── map.py                  # Generate Google Map's link
        ├── optimizer.py            # Untangle the overlapping paths in itinerary
        └── routing.py              # Travel time estimation & itinerary builder
```

## Setup & Running Locally

### Prerequisites

- Python 3.12+
- A [Geoapify](https://www.geoapify.com/) API key for the Places API

### Installation

1. **Create and activate a virtual environment** (or use the existing `.venv` at the repo root):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:

   ```powershell
   pip install django requests python-dotenv
   ```
3. **Configure environment variables**:
   Create a `.env` file in the project root with your Geoapify API key:

   ```env
   GEOAPIFY_PLACES_API_KEY=your_geoapify_api_key_here
   ```
4. **Run the development server**:

   ```powershell
   cd TraceTimeTrip
   python manage.py runserver
   ```

## API Reference

### `POST /api/v1/trace/`

Generates a circular itinerary for the given trip parameters.

#### Request Body

```json
{
  "start_location": {
    "lat": 23.2134357,
    "lon": 77.4078974,
    "address": "Maulana Azad National Institite of Technology Bhopal"
  },
  "start_time": "09:30 AM",
  "end_time": "7:00 PM",
  "transport_mode": "Driving",
  "interests": ["Wildlife", "Sights", "Dining"]
}
```

#### Supported Values

- **Interests** (mapped in `trace_app/analyze_intrests.py`):
  - `Dining` (`catering.restaurant`) — only included if the trip overlaps lunch or dinner
  - `Shopping_mall` (`commercial.shopping_mall`)
  - `Sights` (`tourism.sights`)
  - `Wildlife` (`entertainment.zoo,national_park`)
- **Transport Modes**:
  - `Driving` (15 km search radius, 40 km/h)
  - `Biking` (8 km search radius, 20 km/h)
  - `walking` (5 km search radius, 5 km/h)

#### Response Body

```json
{
  "data": {
    "google_map_link": "https://www.google.com/maps/dir/?api=1&origin=Maulana+Azad+National+Institite+of+Technology+Bhopal&destination=Maulana+Azad+National+Institite+of+Technology+Bhopal&waypoints=Van+Vihar+National+Park%2CBhopal%7CTaj-ul-Masajid%2CBhopal%7CHoney%27s+Kitchen+Official+Bhopal%2CBhopal%7CRemember+Bhopal+Museum%2CBhopal%7CState+Museum%2CBhopal%7CBoat+Club%2CBhopal%7CIndira+Gandhi+Rashtriya+Manav+Sangrahalaya%2CBhopal%7CState+Museum+Bhopal%2CBhopal%7CRegional+Science+Center%2CBhopal&travelmode=driving",
    "itinerary": [
      {
        "name": "Van Vihar National Park",
        "category": "Wildlife",
        "city": "Bhopal",
        "address": "Bhopal, Bhopal - 462001, Madhya Pradesh, India",
        "lat": 23.2295537,
        "lon": 77.3658675,
        "arrival_time": "09:39 AM",
        "departure_time": "11:09 AM",
        "travel_mins": 9,
        "dwell_mins": 90
      },
      {
        "name": "Taj-ul-Masajid",
        "category": "Sights",
        "city": "Bhopal",
        "address": "Taj-ul-Masajid Road, Bhopal, Bhopal - 462001, Madhya Pradesh, India",
        "lat": 23.2629523,
        "lon": 77.3928153,
        "arrival_time": "11:18 AM",
        "departure_time": "12:03 PM",
        "travel_mins": 9,
        "dwell_mins": 45
      },
      {
        "name": "Honey's Kitchen Official Bhopal",
        "category": "Dining",
        "city": "Bhopal",
        "address": "Honey's Kitchen Official Bhopal, Shop no 9, Tarun Market 1250 Tulsi nagar., Main Road 1, Bhopal, Bhopal - 462003, Madhya Pradesh, India",
        "lat": 23.230231,
        "lon": 77.4115543,
        "arrival_time": "12:11 PM",
        "departure_time": "01:11 PM",
        "travel_mins": 8,
        "dwell_mins": 60
      },
      {
        "name": "Remember Bhopal Museum",
        "category": "Sights",
        "city": "Bhopal",
        "address": "Remember Bhopal Museum, Berasia Road, Bhopal, Bhopal - 462001, Madhya Pradesh, India",
        "lat": 23.2924467,
        "lon": 77.4008672,
        "arrival_time": "01:25 PM",
        "departure_time": "02:10 PM",
        "travel_mins": 14,
        "dwell_mins": 45
      },
      {
        "name": "State Museum",
        "category": "Sights",
        "city": "Bhopal",
        "address": "State Museum, Shantivardhan Marg, Ibrahimpura, Bhopal - 462001, Madhya Pradesh, India",
        "lat": 23.2355777,
        "lon": 77.3855503,
        "arrival_time": "02:23 PM",
        "departure_time": "03:08 PM",
        "travel_mins": 13,
        "dwell_mins": 45
      },
      {
        "name": "Boat Club",
        "category": "Sights",
        "city": "Bhopal",
        "address": "Boat Club, Lake View Walk Path, Ibrahimpura, Bhopal - 462001, Madhya Pradesh, India",
        "lat": 23.2429786,
        "lon": 77.3813092,
        "arrival_time": "03:13 PM",
        "departure_time": "03:58 PM",
        "travel_mins": 5,
        "dwell_mins": 45
      },
      {
        "name": "Indira Gandhi Rashtriya Manav Sangrahalaya",
        "category": "Sights",
        "city": "Bhopal",
        "address": "Indira Gandhi Rashtriya Manav Sangrahalaya, Lake View Walk Path, Ibrahimpura, Bhopal - 462001, Madhya Pradesh, India",
        "lat": 23.2326231,
        "lon": 77.3784847,
        "arrival_time": "04:03 PM",
        "departure_time": "04:48 PM",
        "travel_mins": 5,
        "dwell_mins": 45
      },
      {
        "name": "State Museum Bhopal",
        "category": "Sights",
        "city": "Bhopal",
        "address": "State Museum Bhopal, Shantivardhan Marg, Ibrahimpura, Bhopal - 462001, Madhya Pradesh, India",
        "lat": 23.2348191,
        "lon": 77.3851312,
        "arrival_time": "04:53 PM",
        "departure_time": "05:38 PM",
        "travel_mins": 5,
        "dwell_mins": 45
      },
      {
        "name": "Regional Science Center",
        "category": "Sights",
        "city": "Bhopal",
        "address": "Regional Science Center, Shantivardhan Marg, Ibrahimpura, Bhopal - 462001, Madhya Pradesh, India",
        "lat": 23.2361454,
        "lon": 77.3898639,
        "arrival_time": "05:43 PM",
        "departure_time": "06:28 PM",
        "travel_mins": 5,
        "dwell_mins": 45
      }
    ]
  }
}
```
