
from user_input import get_user_inputs
from nasa_fetch import fetch_satellite_data
from analysis import analyze_satellites
from visualization import visualize_satellites

from config import SATELLITES


def main():

    # Get user selections
    user_data = get_user_inputs()

    # Retrieve NASA satellite data
    satellite_tables = fetch_satellite_data(user_data)

    # Analyze satellite positions
    analyze_satellites(satellite_tables)

    # Visualize satellite trajectories
    if satellite_tables:

        visualize_satellites(satellite_tables)

    else:

        print("\nNo satellite data available to visualize.")

    # FINAL PROJECT SUMMARY
    print("\n" + "=" * 45)
    print("MCEN 1030 - NASA SATELLITE TRACKER")
    print("=" * 45)

    print("Data Source: NASA SSCWeb")

    print(
        "Observation Location:",
        user_data["city"]
    )

    print(
        "Time Zone:",
        user_data["timezone"]
    )

    print(
        "Latitude:",
        user_data["latitude"]
    )

    print(
        "Longitude:",
        user_data["longitude"]
    )

    print("Requested Satellites:", SATELLITES)

    print(
        "Data Period:",
        user_data["start_time"],
        "to",
        user_data["end_time"]
    )

    print("\nFETCH:")
    print("Requested spacecraft coordinates from NASA.")

    print("\nPROCESS:")
    print("Converted NASA coordinates into Pandas tables.")

    print("\nANALYZE:")
    print("Calculated spacecraft distances from Earth.")

    print("\nVISUALIZE:")
    print("Plotted satellite trajectories in 3D.")

    print(
        "\nSuccessful Satellites:",
        len(satellite_tables)
    )

    if not satellite_tables:

        print("No usable data returned. Check NASA coverage.")


if __name__ == "__main__":
    main()
