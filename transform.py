import pandas as pd
import json

def transform_data():
    print("Starting transformation (OpenSky Schema)...")
    
    # 1. Process Live Flights Data (OpenSky)
    try:
        with open('live_flights.json', 'r') as f:
            raw_data = json.load(f)
        
        # OpenSky returns 'states': [[...], [...]]
        # Column mapping based on OpenSky docs
        columns = [
            "icao24", "callsign", "origin_country", "time_position", "last_contact",
            "longitude", "latitude", "baro_altitude", "on_ground", "velocity",
            "true_track", "vertical_rate", "sensors", "geo_altitude", "squawk",
            "spi", "position_source"
        ]
        
        states = raw_data.get('states', [])
        
        if not states:
            print("No flight data found.")
            return None, None
            
        df_flights = pd.DataFrame(states, columns=columns)
        
        # trim callsign whitespace
        df_flights['callsign'] = df_flights['callsign'].str.strip()
        
        # Select relevant telemetry columns
        cols_to_keep = [
            'icao24', 'callsign', 'origin_country', 'longitude', 'latitude', 
            'baro_altitude', 'velocity', 'true_track', 'on_ground'
        ]
        
        df_flights = df_flights[cols_to_keep]
        
        # Save raw(ish) flights to CSV
        flights_output = 'live_flights_clean.csv'
        df_flights.to_csv(flights_output, index=False)
        print(f"Saved {len(df_flights)} flights to {flights_output}")
        
    except Exception as e:
        print(f"Error processing flights data: {e}")
        return None, None

    # 2. Process Airports Data (Static)
    try:
        col_names = [
            'airport_id', 'airport_name_static', 'city', 'country', 'iata', 'icao', 
            'lat', 'lon', 'alt', 'timezone', 'dst', 'tz_db', 'type', 'source'
        ]
        
        df_airports = pd.read_csv('airports.dat', header=None, names=col_names, na_values='\\N')
        
        # Filter valid IATA codes
        df_airports = df_airports.dropna(subset=['iata'])
        df_airports['iata'] = df_airports['iata'].astype(str).str.upper()
        
        # Select columns
        airport_cols = ['iata', 'city', 'country', 'lat', 'lon']
        df_airports = df_airports[airport_cols]
        
        airports_output = 'airports_clean.csv'
        df_airports.to_csv(airports_output, index=False)
        print(f"Saved {len(df_airports)} airports to {airports_output}")
        
    except Exception as e:
        print(f"Error processing airports data: {e}")
        return None, None

    return flights_output, airports_output

if __name__ == "__main__":
    transform_data()
