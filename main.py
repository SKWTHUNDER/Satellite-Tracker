
from user_input import get_user_inputs
from nasa_fetch import fetch_satellite_data
from analysis import analyze_satellites
from visualization import visualize_satellites

from config import SATELLITES


def main():

    # GET USER INPUTS
    user_data = get_user_inputs()

    # FETCH SATELLITE DATA
    satellite_tables = fetch_satellite_data(
        user_data
    )

    # ANALYZE SATELLITE PASSES
    analyze_satellites(
        satellite_tables,
        user_data
    )

    # DISPLAY 3D VISUALIZATION
    if satellite_tables:

        visualize_satellites(
            satellite_tables,
            user_data
        )

    else:

        print("\nNo satellite data available to visualize.")

    # FINAL PROJECT SUMMARY
    print("\n" + "=" * 45)
    print("MCEN 1030 - SATELLITE TRACKER")
    print("=" * 45)

    print("Data Source: CelesTrak and Skyfield")

    print("Observation Location:", user_data["city"])

    print("Time Zone:", user_data["timezone"])

    print("Requested Satellites:", list(SATELLITES.keys()))

    print(
        "Successfully Retrieved:",
        list(satellite_tables.keys())
    )

    print(
        "Date Range:",
        user_data["start_time"],
        "to",
        user_data["end_time"]
    )


if __name__ == "__main__":
    main()
