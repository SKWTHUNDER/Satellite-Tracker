
import requests
import pandas as pd

from skyfield.api import EarthSatellite, load

from config import (
    SATELLITES,
    CELESTRAK_URL,
    MAX_TLE_OFFSET_DAYS,
    SAMPLE_INTERVAL_SECONDS
)


def fetch_satellite_data(user_data):

    satellite_tables = {}

    ts = load.timescale(builtin=True)

    start = pd.Timestamp(user_data["start_time"])
    end = pd.Timestamp(user_data["end_time"])

    start = start.tz_convert("UTC")
    end = end.tz_convert("UTC")

    print("\n================================")
    print("FETCHING SATELLITE ORBITAL DATA")
    print("================================")

    for satellite_name, norad_id in SATELLITES.items():

        print("\n--------------------------------")
        print("SATELLITE:", satellite_name)
        print("--------------------------------")

        try:

            # RETRIEVE CURRENT ORBITAL ELEMENTS
            response = requests.get(
                CELESTRAK_URL,
                params={
                    "CATNR": norad_id,
                    "FORMAT": "TLE"
                },
                timeout=60
            )

            response.raise_for_status()

            lines = [
                line.strip()
                for line in response.text.splitlines()
                if line.strip()
            ]

            line1 = next(
                (line for line in lines if line.startswith("1 ")),
                None
            )

            line2 = next(
                (line for line in lines if line.startswith("2 ")),
                None
            )

            if line1 is None or line2 is None:

                print("No valid orbital elements returned.")

                continue

            # CREATE SATELLITE OBJECT
            satellite = EarthSatellite(
                line1,
                line2,
                satellite_name,
                ts
            )

            # CHECK TLE DATE
            epoch = satellite.epoch.utc_datetime()

            start_dt = start.to_pydatetime()
            end_dt = end.to_pydatetime()

            offset_start = abs(
                (start_dt - epoch).total_seconds()
            ) / 86400

            offset_end = abs(
                (end_dt - epoch).total_seconds()
            ) / 86400

            max_offset = max(offset_start, offset_end)

            print("NORAD ID:", norad_id)
            print("Orbital element epoch:", epoch)

            if max_offset > MAX_TLE_OFFSET_DAYS:

                print(
                    "DATE RANGE TOO FAR FROM CURRENT ORBITAL DATA."
                )

                print(
                    "Maximum allowed offset:",
                    MAX_TLE_OFFSET_DAYS,
                    "days."
                )

                print(
                    "Please select dates closer to the latest "
                    "orbital element date."
                )

                continue

            # CREATE TIME SAMPLES
            sample_times = pd.date_range(
                start=start,
                end=end,
                freq=f"{SAMPLE_INTERVAL_SECONDS}s"
            )

            if len(sample_times) == 0:

                sample_times = pd.DatetimeIndex([start])

            if sample_times[-1] < end:

                sample_times = sample_times.append(
                    pd.DatetimeIndex([end])
                )

            sky_times = ts.from_datetimes(
                sample_times.to_pydatetime().tolist()
            )

            # CALCULATE SATELLITE POSITIONS
            position = satellite.at(
                sky_times
            ).position.km

            # CREATE DATAFRAME
            df = pd.DataFrame({
                "Time": sample_times,
                "X": position[0],
                "Y": position[1],
                "Z": position[2]
            })

            satellite_tables[satellite_name] = {
                "satellite": satellite,
                "positions": df,
                "times": sky_times,
                "epoch": epoch
            }

            print("SUCCESS!")
            print("Data points:", len(df))

        except Exception as error:

            print(
                "ERROR retrieving",
                satellite_name,
                ":",
                error
            )

    print("\n================================")
    print("DATA RETRIEVAL COMPLETE")
    print("================================")

    print(
        "Successfully retrieved:",
        list(satellite_tables.keys())
    )

    return satellite_tables
