
import requests
import pandas as pd

from config import (
    URL,
    BASE_URL,
    SATELLITES,
    COORDINATE_SYSTEMS,
    RESOLUTION_FACTOR
)


def unwrap(value):

    if (
        isinstance(value, list)
        and len(value) == 2
        and isinstance(value[0], str)
        and ("." in value[0] or value[0] == "CoordinateSystem")
    ):
        return value[1]

    return value


def as_list(value):

    value = unwrap(value)

    if value is None:
        return []

    if isinstance(value, list):
        return [unwrap(item) for item in value]

    return [value]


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


def numeric_values(value):

    values = as_list(value)

    try:
        return [float(v) for v in values]

    except (TypeError, ValueError):
        return []


def fetch_satellite_data(user_data):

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

    # RETRIEVE NASA CATALOG
    try:

        response = requests.get(
            BASE_URL + "/observatories",
            headers={"Accept": "application/json"},
            timeout=40
        )

        response.raise_for_status()

        catalog = unwrap(response.json())

        catalog_items = find_satellites(catalog)

        catalog_ids = {
            str(item.get("Id", "")).lower()
            for item in catalog_items
        }

        print("\nNASA catalog loaded.")
        print("Catalog entries:", len(catalog_items))

    except Exception as error:

        print("Could not retrieve NASA catalog.")
        print("Error:", error)

        return satellite_tables

    # REQUEST EACH SATELLITE
    for sat_id in SATELLITES:

        if sat_id not in catalog_ids:

            print("\n", sat_id, "- NOT FOUND IN NASA CATALOG")

            continue

        print("\nRequesting:", sat_id)

        try:

            endpoint = (
                f"{URL}/{sat_id}/"
                f"{START_TIME},{END_TIME}/"
                f"{COORDINATE_SYSTEMS}/"
            )

            response = requests.get(
                endpoint,
                params={
                    "resolutionFactor": RESOLUTION_FACTOR
                },
                headers={"Accept": "application/json"},
                timeout=60
            )

            response.raise_for_status()

            # UNWRAP NASA RESPONSE
            result = unwrap(response.json())

            data_result = unwrap(result["Result"])

            satellite_list = as_list(
                data_result.get("Data", [])
            )

            if not satellite_list:

                print(sat_id, "- NASA returned no data.")

                continue

            # PROCESS SATELLITE DATA
            for sat_item in satellite_list:

                sat_data = unwrap(sat_item)

                # GET TIMESTAMPS
                times = as_list(
                    sat_data.get("Time", [])
                )

                times = [
                    unwrap(t) for t in times
                ]

                times = pd.to_datetime(
                    times,
                    utc=True,
                    errors="coerce"
                )

                # GET COORDINATE SYSTEMS
                coordinates = as_list(
                    sat_data.get("Coordinates", [])
                )

                coordinate_data = {}

                for i, coord_item in enumerate(coordinates):

                    coord = unwrap(coord_item)

                    coordinate_system = unwrap(
                        coord.get("CoordinateSystem", "")
                    )

                    if isinstance(coordinate_system, dict):

                        coordinate_system = coordinate_system.get(
                            "value",
                            coordinate_system.get("Value", "")
                        )

                    coordinate_system = str(
                        coordinate_system
                    ).lower()

                    # Use request order if NASA does not
                    # provide a recognizable coordinate label.
                    if "gse" in coordinate_system:
                        system = "gse"

                    elif "geo" in coordinate_system:
                        system = "geo"

                    elif i == 0:
                        system = "gse"

                    elif i == 1:
                        system = "geo"

                    else:
                        continue

                    coordinate_data[system] = {
                        "X": numeric_values(coord.get("X", [])),
                        "Y": numeric_values(coord.get("Y", [])),
                        "Z": numeric_values(coord.get("Z", []))
                    }

                # GSE IS REQUIRED FOR YOUR EXISTING GRAPH
                if "gse" not in coordinate_data:

                    print(sat_id, "- GSE coordinates missing.")

                    continue

                gse = coordinate_data["gse"]

                n = min(
                    len(times),
                    len(gse["X"]),
                    len(gse["Y"]),
                    len(gse["Z"])
                )

                if n == 0:

                    print(sat_id, "- No usable timestamps or coordinates.")

                    continue

                # CREATE DATAFRAME
                df = pd.DataFrame({
                    "Time": times[:n],
                    "X": gse["X"][:n],
                    "Y": gse["Y"][:n],
                    "Z": gse["Z"][:n]
                })

                # ADD GEO COORDINATES
                if "geo" in coordinate_data:

                    geo = coordinate_data["geo"]

                    for axis in ["X", "Y", "Z"]:

                        values = geo[axis][:n]

                        if len(values) < n:

                            values += [float("nan")] * (
                                n - len(values)
                            )

                        df["GEO_" + axis] = values

                else:

                    print(
                        sat_id,
                        "- GEO coordinates unavailable."
                    )

                    for axis in ["X", "Y", "Z"]:

                        df["GEO_" + axis] = float("nan")

                # CLEAN DATA
                for column in [
                    "X", "Y", "Z",
                    "GEO_X", "GEO_Y", "GEO_Z"
                ]:

                    df[column] = pd.to_numeric(
                        df[column],
                        errors="coerce"
                    )

                df = df.dropna(
                    subset=["Time", "X", "Y", "Z"]
                )

                df = df.reset_index(drop=True)

                if not df.empty:

                    satellite_tables[sat_id] = df

                    print(
                        sat_id,
                        "- SUCCESS!",
                        len(df),
                        "data points"
                    )

                    print(df.head().to_string(index=False))

                    break

            if sat_id not in satellite_tables:

                print(
                    sat_id,
                    "- No usable satellite positions found."
                )

        except Exception as error:

            print(sat_id, "- ERROR:", error)

    print("\n================================")
    print("NASA DATA RETRIEVAL COMPLETE")
    print("================================")

    print(
        "Successfully processed:",
        list(satellite_tables.keys())
    )

    print(
        "Number of satellites:",
        len(satellite_tables)
    )

    return satellite_tables
