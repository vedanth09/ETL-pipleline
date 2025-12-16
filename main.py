import extract
import transform
import load
import sys

def run_pipeline():
    print("==========================================")
    print("       FLIGHT DATA ELT PIPELINE           ")
    print("==========================================")

    # Step 1: Extract
    print("\n>>> STEP 1: EXTRACTION")
    flights = extract.fetch_live_flights()
    if flights is None: 
        print("Extraction failed (Flights). Exiting.")
        sys.exit(1)
        
    airports_file = extract.fetch_airports_data()
    if not airports_file:
        print("Extraction failed (Airports). Exiting.")
        sys.exit(1)

    # Step 2: Transform (Prepare for Staging)
    print("\n>>> STEP 2: TRANSFORMATION (STAGING PREP)")
    flights_csv, airports_csv = transform.transform_data()
    if not flights_csv or not airports_csv:
        print("Transformation failed. Exiting.")
        sys.exit(1)

    # Step 3: Load & Join (ELT)
    print("\n>>> STEP 3: LOADING & SQL JOIN")
    load.load_and_join_data(flights_csv, airports_csv)
    
    print("\n==========================================")
    print("       PIPELINE COMPLETED SUCCESSFULLY    ")
    print("==========================================")

if __name__ == "__main__":
    run_pipeline()
