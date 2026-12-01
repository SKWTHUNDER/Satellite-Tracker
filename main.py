
from user_input import get_user_inputs
from nasa_fetch import fetch_satellite_data
from analysis import analyze_satellites
from visualization import visualize_satellites

from config import SATELLITES


def main():

    # STEP 1: GET USER INPUTS
    user_data = get_user_inputs()

    # STEP 2: FETCH NASA DATA
    satellite_tables = fetch_satellite_data(user_data)

    # STEP 3: ANALYZE SATELLITES
    analyze_satellites(
        satellite_tables,
        user_data
    )

    # STEP 4: VISUALIZE SATELLITES
    if satellite_tables:

        visualize_satellites(satellite_tables)

    else:

        print("\nNo satellite data available to visualize.")

    # FINAL PROJECT SUMMARY
    print("\n" + "=" * 45)
    print("MCEN 1030 - NASA SATELLITE TRACKER")
    print("=" * 45)

    print("Data Source: NASA SSCWeb")

    print("Observation Location:", user_data["city"])

    print("Time Zone:", user_data["timezone"])

    print("Latitude:", user_data["latitude"])

    print("Longitude:", user_data["longitude"])

    print("Requested Satellites:", SATELLITES)

    print(
        "Successfully Retrieved:",
        list(satellite_tables.keys())
    )

    print(
        "Data Period:",
        user_data["start_time"],
        "to",
        user_data["end_time"]
    )


if __name__ == "__main__":
    main()
