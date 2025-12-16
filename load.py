from google.cloud import bigquery
import os
from dotenv import load_dotenv

load_dotenv()

def load_and_join_data(flights_csv, airports_csv):
    print("Starting ELT process in BigQuery (OpenSky Schema)...")
    
    # Initialize Client
    try:
        client = bigquery.Client()
    except Exception as e:
        print(f"Failed to initialize BigQuery client: {e}")
        return

    # Configuration
    dataset_id = "flight_data_etl"
    project_id = client.project
    dataset_ref = f"{project_id}.{dataset_id}"
    
    # Tables
    flights_table = "staging_flights"
    airports_table = "staging_airports"
    final_table = "live_air_traffic" # Changed name to reflect nature of data

    # 1. Create Dataset
    try:
        client.get_dataset(dataset_ref)
    except Exception:
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = "US"
        client.create_dataset(dataset)

    # Helper
    def upload_csv(file_path, table_name):
        table_ref = f"{dataset_ref}.{table_name}"
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            autodetect=True,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )
        with open(file_path, "rb") as source_file:
            client.load_table_from_file(source_file, table_ref, job_config=job_config).result()
        print(f"Uploaded {table_name}.")

    # 2. Upload
    try:
        upload_csv(flights_csv, flights_table)
        upload_csv(airports_csv, airports_table)
    except Exception as e:
        print(f"Error uploading raw tables: {e}")
        return

    # 3. Create Final Table (Cleaned Telemetry)
    # Note: OpenSky doesn't easily join with Airports.dat on IATA.
    # We will create a clean table of the live telemetry.
    print("Running SQL Clean/Create...")
    
    query = f"""
    CREATE OR REPLACE TABLE `{dataset_ref}.{final_table}` AS
    SELECT 
        icao24,
        callsign,
        origin_country,
        longitude,
        latitude,
        baro_altitude AS altitude_meters,
        velocity AS velocity_mps,
        true_track AS heading,
        on_ground,
        CURRENT_TIMESTAMP() as ingestion_time
    FROM `{dataset_ref}.{flights_table}`
    WHERE longitude IS NOT NULL AND latitude IS NOT NULL
    """
    
    try:
        client.query(query).result()
        print(f"ELT Complete! Final table: {final_table}")
    except Exception as e:
        print(f"Error executing SQL: {e}")

if __name__ == "__main__":
    load_and_join_data('live_flights_clean.csv', 'airports_clean.csv')
