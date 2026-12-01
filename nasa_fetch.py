
import requests
import pandas as pd

from config import (
    URL,
    BASE_URL,
    SATELLITES,
    COORDINATE_SYSTEM,
    RESOLUTION_FACTOR
)


def unwrap(value):
    if (isinstance(value, list)
        and len(value) == 2
        and isinstance(value[0], str)):
        return value[1]

    return value


# Find satellite information in NASA catalog
def find_satellites(obj):

    found = []

    if isinstance(obj, dict):

        if "Id" in obj:
            found.append(obj)

        for value in obj.values():
            found.extend(find_satellites(value))

    elif isinstance(obj, list):

        for value in obj:
            found.extend(find_satellites(value))

    return found


# FETCH DATA FROM NASA
def fetch_satellite_data(user_data):

    # Convert selected dates into NASA time format
    START_TIME = user_data["start_time"].strftime(
        "%Y%m%dT%H%M%SZ"
    )

    END_TIME = user_data["end_time"].strftime(
        "%Y%m%dT%H%M%SZ"
    )

    satellite_tables = {}

    print("\n================================")
    print("FETCHING NASA SATELLITE DATA")
    print("================================")

    print("Start:", START_TIME)
    print("End:", END_TIME)
    print("Satellites:", SATELLITES)

    # Retrieve available satellites
    try:

        response = requests.get(
            BASE_URL + "/observatories",
            headers={"Accept": "application/json"},
            timeout=40
        )

        response.raise_for_status()

        catalog = unwrap(response.json())

        catalog_items = find_satellites(catalog)

        print("\nNASA catalog loaded.")
        print("Catalog entries:", len(catalog_items))

    except Exception as error:

        print("Could not retrieve NASA satellite catalog.")
        print("Error:", error)

        return satellite_tables

    # Check that requested satellites exist
    catalog_ids = {
        str(item.get("Id", "")).lower()
        for item in catalog_items
    }

    for sat_id in SATELLITES:

        if sat_id in catalog_ids:
            print("\nSatellite available:", sat_id)

        else:
            print("\nSatellite not found in NASA catalog:", sat_id)

    # Retrieve data for each satellite
    for sat_id in SATELLITES:

        if sat_id not in catalog_ids:
            continue

        try:

            endpoint = (
                f"{URL}/{sat_id}/"
                f"{START_TIME},{END_TIME}/{COORDINATE_SYSTEM}/"
            )

            response = requests.get(
                endpoint,
                params={"resolutionFactor": RESOLUTION_FACTOR},
                headers={"Accept": "application/json"},
                timeout=60
            )

            response.raise_for_status()

            # Step 1: Unwrap NASA response
            result = unwrap(response.json())

            # Step 2: Get Result section
            data_result = unwrap(result["Result"])

            # Step 3: Get satellite list
            satellite_list = unwrap(data_result["Data"])

            if isinstance(satellite_list, dict):
                satellite_list = [satellite_list]

            for sat_item in satellite_list:

                sat_data = unwrap(sat_item)

                # Step 4: Get coordinate list
                coordinates = unwrap(
                    sat_data.get("Coordinates", [])
                )

                if isinstance(coordinates, dict):
                    coordinates = [coordinates]

                for coord_item in coordinates:

                    coord = unwrap(coord_item)

                    x = unwrap(coord.get("X", []))
                    y = unwrap(coord.get("Y", []))
                    z = unwrap(coord.get("Z", []))

                    if not all(
                        isinstance(v, list)
                        for v in [x, y, z]
                    ):
                        continue

                    n = min(len(x), len(y), len(z))

                    if n == 0:
                        continue

                    # Step 5: Create Pandas table
                    df = pd.DataFrame({
                        "X": x[:n],
                        "Y": y[:n],
                        "Z": z[:n]
                    })

                    for column in ["X", "Y", "Z"]:

                        df[column] = pd.to_numeric(
                            df[column],
                            errors="coerce"
                        )

                    df = df.dropna()

                    if not df.empty:

                        satellite_tables[sat_id] = df

                        break

                if sat_id in satellite_tables:
                    break

            if sat_id in satellite_tables:

                print("\n", sat_id, "- SUCCESS!")

                print(
                    "Data points:",
                    len(satellite_tables[sat_id])
                )

                print(
                    satellite_tables[sat_id].head().to_string(
                        index=False
                    )
                )

            else:

                print(sat_id, "- No usable coordinates.")

        except Exception as error:

            print(sat_id, "- ERROR:", error)

    print("\n================================")
    print(
        "Satellites successfully processed:",
        len(satellite_tables)
    )

    return satellite_tables
