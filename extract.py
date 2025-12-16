import requests
import json
import os
import pandas as pd

# OpenSky Network API (Public)
OPENSKY_URL = "https://opensky-network.org/api/states/all"
AIRPORTS_URL = "https://raw.githubusercontent.com/jpatokal/openflights/master/data/airports.dat"

def fetch_live_flights():
    """Fetching live flight data (State Vectors) from OpenSky Network"""
    print(f"Fetching live flight data from {OPENSKY_URL}...")
    
    try:
        # Bounding box for Europe (just to limit size/load for demo) or generic
        # params = {'lamin': 45.8389, 'lomin': 5.9962, 'lamax': 47.8229, 'lomax': 10.5226} # Switzerland area example
        # Let's try to get a broader set or just top N result by not modifying params too much.
        # OpenSky returns ALL states if no params, which is huge. Let's limit to a region to be polite/fast.
        # Bounding Box: US East Coast roughly
        params = {
            'lamin': 24.396308,
            'lomin': -125.0,
            'lamax': 49.384358,
            'lomax': -66.93457
        }

        response = requests.get(OPENSKY_URL, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # Save raw JSON
        with open('live_flights.json', 'w') as f:
            json.dump(data, f, indent=4)
            
        count = len(data.get('states', [])) if data.get('states') else 0
        print(f"Successfully fetched {count} live flight states.")
        print("Saved raw flight data to live_flights.json")
        return 'live_flights.json'

    except requests.exceptions.RequestException as e:
        print(f"Error fetching flight data: {e}")
        return None

def fetch_airports_data():
    """Downloads the airports.dat file from OpenFlights"""
    print(f"Downloading airports data from {AIRPORTS_URL}...")
    try:
        response = requests.get(AIRPORTS_URL)
        response.raise_for_status()
        
        with open('airports.dat', 'wb') as f:
            f.write(response.content)
            
        print("Successfully downloaded airports.dat")
        return 'airports.dat'
    except Exception as e:
        print(f"Error downloading airports data: {e}")
        return None

if __name__ == "__main__":
    fetch_live_flights()
    fetch_airports_data()
