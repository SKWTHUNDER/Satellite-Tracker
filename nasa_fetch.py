
import requests
import pandas as pd
import re

from config import (
    URL,
    BASE_URL,
    SATELLITES,
    SATELLITE_ALIASES,
    COORDINATE_SYSTEM,
    RESOLUTION_FACTOR,
    REQUEST_TIMEOUT
)


def unwrap(value):

    if (
        isinstance(value, list)
        and len(value) == 2
        and isinstance(value[0], str)
    ):
        return value[1]

    return value


def as_list(value):

    value = unwrap(value)

    if value is None:
        return []

    if isinstance(value, list):
        return [unwrap(item) for item in value]

    return [unwrap(value)]


def normalize(value):

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(unwrap(value)).lower()
    )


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


def resolve_satellite(catalog_items, satellite_name):

    aliases = SATELLITE_ALIASES[satellite_name]

    id_aliases = {
        normalize(value)
        for value in aliases["ids"]
    }

    name_aliases = {
        normalize(value)
        for value in aliases["names"]
    }

    matches = []

    for item in catalog_items:

        sat_id = normalize(item.get("Id", ""))
        sat_name = normalize(item.get("Name", ""))

        if sat_id in id_aliases:

            matches.append((0, item))

        elif sat_name in name_aliases:

            matches.append((1, item))

        elif satellite_name == "Landsat 8" and (
            "landsat8" in sat_id
            or "landsat8" in sat_name
            or "ldcm" in sat_id
            or "ldcm" in sat_name
        ):

            matches.append((2, item))

        elif satellite_name == "Hubble Space Telescope" and (
            "hubble" in sat_name
            or sat_id == "hst"
        ):

            matches.append((2, item))

        elif satellite_name == "ISS" and (
            "internationalspacestation" in sat_name
            or sat_id == "iss"
        ):

            matches.append((2, item))

    if matches:

        matches.sort(key=lambda match: match[0])

        return matches[0][1]

    return None


def numeric_values(value):

    value = unwrap(value)

    if not isinstance(value, list):
        return []

    values = []

    for item in value:

        try:
            values.append(float(item))

        except (ValueError, TypeError):
            pass

    return values


def fetch_satellite_data(user_data):

    start_time = user_data["start_time"].strftime(
        "%Y%m%dT%H%M%SZ"
    )

    end_time = user_data["end_time"].strftime(
        "%Y%m%dT%H%M%SZ"
    )

    satellite_tables = {}

    print("\n================================")
    print("FETCHING NASA SATELLITE DATA")
    print("================================")

    print("Start:", start_time)
    print("End:", end_time)

    # RETRIEVE NASA CATALOG
    try:

        response = requests.get(
            BASE_URL + "/observatories",
            headers={"Accept": "application/json"},
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        catalog = unwrap(response.json())

        catalog_items = find_satellites(catalog)

        print("\nNASA catalog loaded.")
        print("Catalog entries:", len(catalog_items))

    except Exception as error:

        print("Could not retrieve NASA catalog.")
        print("Error:", error)

        return satellite_tables

    # FIND AND REQUEST EACH SATELLITE
    for satellite_name in SATELLITES:

        print("\n--------------------------------")
        print("SATELLITE:", satellite_name)
        print("--------------------------------")

        match = resolve_satellite(
            catalog_items,
            satellite_name
        )

        if match is None:

            print(
                "NOT FOUND: This satellite was not matched "
                "in the NASA SSCWeb catalog."
            )

            # Print potentially related entries to help
            # identify a different catalog name.
            search_term = satellite_name.split()[0].lower()

            for item in catalog_items:

                name = str(item.get("Name", "")).lower()

                if search_term in name:

                    print(
                        "Related catalog entry:",
                        item.get("Id"),
                        item.get("Name")
                    )

            continue

        sat_id = unwrap(match.get("Id", ""))

        print("NASA ID:", sat_id)
        print("NASA Name:", unwrap(match.get("Name", "")))

        try:

            endpoint = (
                f"{URL}/{sat_id}/"
                f"{start_time},{end_time}/"
                f"{COORDINATE_SYSTEM}/"
            )

            response = requests.get(
                endpoint,
                params={
                    "resolutionFactor": RESOLUTION_FACTOR
                },
                headers={"Accept": "application/json"},
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            # UNWRAP NASA RESPONSE
            result = unwrap(response.json())

            data_result = unwrap(
                result.get("Result", result)
            )

            satellite_list = as_list(
                data_result.get("Data", [])
            )

            if not satellite_list:

                print("NASA returned no data.")

                continue

            # PROCESS COORDINATES
            for sat_item in satellite_list:

                sat_data = unwrap(sat_item)

                coordinates = as_list(
                    sat_data.get("Coordinates", [])
                )

                for coord_item in coordinates:

                    coord = unwrap(coord_item)

                    x = numeric_values(
                        coord.get("X", [])
                    )

                    y = numeric_values(
                        coord.get("Y", [])
                    )

                    z = numeric_values(
                        coord.get("Z", [])
                    )

                    n = min(
                        len(x),
                        len(y),
                        len(z)
                    )

                    if n == 0:
                        continue

                    df = pd.DataFrame({
                        "X": x[:n],
                        "Y": y[:n],
                        "Z": z[:n]
                    })

                    df = df.dropna().reset_index(drop=True)

                    if not df.empty:

                        satellite_tables[satellite_name] = df

                        print(
                            "\nSUCCESS!",
                            satellite_name
                        )

                        print(
                            "Data points:",
                            len(df)
                        )

                        print(df.head().to_string(index=False))

                        break

                if satellite_name in satellite_tables:
                    break

            if satellite_name not in satellite_tables:

                print(
                    "No usable coordinates were returned."
                )

        except Exception as error:

            print(
                "ERROR retrieving",
                satellite_name,
                ":",
                error
            )

    print("\n================================")
    print("NASA DATA RETRIEVAL COMPLETE")
    print("================================")

    print(
        "Successfully retrieved:",
        list(satellite_tables.keys())
    )

    print(
        "Number of satellites:",
        len(satellite_tables)
    )

    return satellite_tables
