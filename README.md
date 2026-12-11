# TraceTimeTrip (TTT)

A Django-based REST API that builds time-aware, circular trip itineraries around a starting location using nearby points of interest from the Geoapify Places API.

## Overview

Given a starting coordinate, time window (`start_time` to `end_time`), transport mode, and a list of interests, TraceTimeTrip:

1. **Analyzes interests & meal windows** (`trace_app/analyze_intrests.py`): Filters out `Dining` if the trip window does not overlap lunch (`12:00 PM – 02:00 PM`) or dinner (`07:00 PM – 09:00 PM`), and maps each interest to Geoapify place categories.
2. **Fetches candidate places** (`trace_app/places.py`): Queries the Geoapify Places API within a transport-mode-specific radius around `start_location`.
3. **Builds a circular itinerary** (`trace_app/routing.py`): Greedily selects the nearest unvisited spot per category in round-robin order, estimating travel times with a Haversine-based road-distance approximation and ensuring enough time remains to return to the start location before `end_time`.

## Project Structure

```text
TTT/
├── input_json.json                 # Sample request payload
├── output_json.json                # Target/planned response schema reference
└── TraceTimeTrip/
    ├── manage.py
    ├── master/
    │   ├── settings.py
    │   └── urls.py                 # Mounts /api/v1/trace/
    └── trace_app/
        ├── views.py                # POST /api/v1/trace/ handler
        ├── orchestrator.py         # Coordinates spot discovery & routing
        ├── analyze_intrests.py     # Category mapping, search radius & meal checks
        ├── places.py               # Geoapify Places API client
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
  "end_time": "02:00 PM",
  "transport_mode": "Driving",
  "interests": ["Wildlife", "Sights", "Dining"],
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
  "data": [
    {
      "name": "Van Vihar National Park",
      "category": "Wildlife",
      "address": "Bhopal, Bhopal - 462001, Madhya Pradesh, India",
      "lat": 23.2295537,
      "lon": 77.3658675,
      "arrival_time": "09:39 AM",
      "departure_time": "11:09 AM",
      "travel_mins": 9,
      "dwell_mins": 90
    },
    {
      "name": "Boat Club",
      "category": "Sights",
      "address": "Boat Club, Lake View Walk Path, Ibrahimpura, Bhopal - 462001, Madhya Pradesh, India",
      "lat": 23.2429786,
      "lon": 77.3813092,
      "arrival_time": "11:14 AM",
      "departure_time": "11:59 AM",
      "travel_mins": 5,
      "dwell_mins": 45
    },
    {
      "name": "Bapu Ki Kutia",
      "category": "Dining",
      "address": "Bapu Ki Kutia, MD3110, Bhopal, Bhopal - 462003, Madhya Pradesh, India",
      "lat": 23.2387189,
      "lon": 77.4024992,
      "arrival_time": "12:04 PM",
      "departure_time": "01:04 PM",
      "travel_mins": 5,
      "dwell_mins": 60
    },
    {
      "name": "Rani Kamlapati Mahal",
      "category": "Sights",
      "address": "Rani Kamlapati Mahal, MD3113, Ibrahimpura, Bhopal - 462001, Madhya Pradesh, India",
      "lat": 23.2509164,
      "lon": 77.3978449,
      "arrival_time": "01:09 PM",
      "departure_time": "01:54 PM",
      "travel_mins": 5,
      "dwell_mins": 45
    }
  ]
}
```
