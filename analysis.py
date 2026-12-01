
import numpy as np
import pandas as pd

from zoneinfo import ZoneInfo
from skyfield.api import load, wgs84

from config import (
    MIN_ELEVATION_DEG,
    SUN_ALTITUDE_LIMIT,
    PASS_SAMPLE_SECONDS
)


def format_time(timestamp, local_timezone):

    return pd.Timestamp(timestamp).tz_convert(
        local_timezone
    ).strftime("%a, %b %d, %Y at %I:%M:%S %p %Z")


def consecutive_groups(mask):

    indices = np.flatnonzero(mask)

    if len(indices) == 0:
        return []

    splits = np.where(
        np.diff(indices) > 1
    )[0] + 1

    return np.split(indices, splits)


def analyze_satellites(satellite_tables, user_data):

    print("\n================================")
    print("SATELLITE PASS ANALYSIS")
    print("================================")

    if not satellite_tables:

        print("No satellite data available.")

        return

    latitude = user_data["latitude"]
    longitude = user_data["longitude"]

    local_timezone = ZoneInfo(
        user_data["timezone_name"]
    )

    observer = wgs84.latlon(
        latitude,
        longitude
    )

    ts = load.timescale(builtin=True)

    ephemeris = load("de421.bsp")

    start_time = ts.from_datetime(
        pd.Timestamp(
            user_data["start_time"]
        ).to_pydatetime()
    )

    end_time = ts.from_datetime(
        pd.Timestamp(
            user_data["end_time"]
        ).to_pydatetime()
    )

    print("City:", user_data["city"])

    print("Latitude:", latitude)

    print("Longitude:", longitude)

    print(
        "Viewing threshold:",
        MIN_ELEVATION_DEG,
        "degrees"
    )

    print(
        "Nighttime threshold:",
        SUN_ALTITUDE_LIMIT,
        "degrees solar altitude"
    )

    # ANALYZE EACH SATELLITE
    for satellite_name, data in satellite_tables.items():

        satellite = data["satellite"]

        print("\n================================")
        print("SATELLITE:", satellite_name.upper())
        print("================================")

        # CALCULATE POSITIONS RELATIVE TO CITY
        relative_position = (
            satellite - observer
        ).at(data["times"])

        altitude, azimuth, distance = (
            relative_position.altaz()
        )

        # CLOSEST APPROACH WHILE ABOVE 10 DEGREES
        above_horizon = (
            altitude.degrees >= MIN_ELEVATION_DEG
        )

        if np.any(above_horizon):

            visible_indices = np.flatnonzero(
                above_horizon
            )

            closest_index = visible_indices[
                np.argmin(
                    distance.km[visible_indices]
                )
            ]

            closest_time = data["positions"]["Time"].iloc[
                closest_index
            ]

            print("\nCLOSEST APPROACH WHILE ABOVE 10 DEGREES")

            print(
                "Date and time:",
                format_time(
                    closest_time,
                    local_timezone
                )
            )

            print(
                "Distance:",
                round(
                    distance.km[closest_index],
                    2
                ),
                "km"
            )

            print(
                "Elevation:",
                round(
                    altitude.degrees[closest_index],
                    2
                ),
                "degrees"
            )

        else:

            print(
                "\nNo positions above the selected elevation "
                "threshold were sampled."
            )

        # FIND PASSES ABOVE THE HORIZON
        event_times, events = satellite.find_events(
            observer,
            start_time,
            end_time,
            altitude_degrees=MIN_ELEVATION_DEG
        )

        initial_altitude = (
            satellite - observer
        ).at(start_time).altaz()[0].degrees

        open_pass = (
            start_time
            if initial_altitude >= MIN_ELEVATION_DEG
            else None
        )

        passes = []

        for event_time, event in zip(
            event_times,
            events
        ):

            # RISE
            if event == 0:

                open_pass = event_time

            # SET
            elif event == 2:

                if open_pass is None:
                    open_pass = start_time

                if event_time.tt > open_pass.tt:

                    passes.append((
                        open_pass,
                        event_time
                    ))

                open_pass = None

        # HANDLE A PASS STILL ABOVE THE HORIZON AT END TIME
        if open_pass is not None:

            if end_time.tt > open_pass.tt:

                passes.append((
                    open_pass,
                    end_time
                ))

        print("\nPASSES ABOVE 10 DEGREES")

        if not passes:

            print("No passes above 10 degrees found.")

            continue

        nighttime_pass_count = 0

        for pass_number, (rise_time, set_time) in enumerate(
            passes,
            start=1
        ):

            # SAMPLE THE PASS
            pass_start = rise_time.utc_datetime()
            pass_end = set_time.utc_datetime()

            pass_dates = pd.date_range(
                start=pass_start,
                end=pass_end,
                freq=f"{PASS_SAMPLE_SECONDS}s"
            )

            if len(pass_dates) == 0:

                pass_dates = pd.DatetimeIndex(
                    [pass_start]
                )

            if pass_dates[-1] < pd.Timestamp(pass_end):

                pass_dates = pass_dates.append(
                    pd.DatetimeIndex([pass_end])
                )

            pass_times = ts.from_datetimes(
                pass_dates.to_pydatetime().tolist()
            )

            # SATELLITE POSITION RELATIVE TO CITY
            pass_position = (
                satellite - observer
            ).at(pass_times)

            pass_altitude, pass_azimuth, pass_distance = (
                pass_position.altaz()
            )

            # HIGHEST ELEVATION
            peak_index = np.argmax(
                pass_altitude.degrees
            )

            # CLOSEST DISTANCE DURING PASS
            closest_index = np.argmin(
                pass_distance.km
            )

            print("\nPASS", pass_number)

            print(
                "Rise:",
                format_time(
                    pass_start,
                    local_timezone
                )
            )

            print(
                "Set:",
                format_time(
                    pass_end,
                    local_timezone
                )
            )

            print(
                "Maximum elevation:",
                round(
                    pass_altitude.degrees[peak_index],
                    2
                ),
                "degrees"
            )

            print(
                "Highest point time:",
                format_time(
                    pass_dates[peak_index],
                    local_timezone
                )
            )

            print(
                "Closest distance during pass:",
                round(
                    pass_distance.km[closest_index],
                    2
                ),
                "km"
            )

            # CHECK SUN ALTITUDE
            sun_position = (
                ephemeris["sun"] - observer
            ).at(pass_times)

            sun_altitude = sun_position.altaz()[0].degrees

            # CHECK IF SATELLITE IS ILLUMINATED
            sunlit = np.asarray(
                satellite.at(pass_times).is_sunlit(
                    ephemeris
                ),
                dtype=bool
            )

            # NIGHTTIME VIEWING CONDITIONS
            nighttime_visible = (
                (pass_altitude.degrees >= MIN_ELEVATION_DEG)
                & (sun_altitude <= SUN_ALTITUDE_LIMIT)
                & sunlit
            )

            night_groups = consecutive_groups(
                nighttime_visible
            )

            print("\nNIGHTTIME VIEWING POSSIBLE:")

            if night_groups:

                nighttime_pass_count += 1

                print("YES")

                for window_number, indices in enumerate(
                    night_groups,
                    start=1
                ):

                    print(
                        "Viewing window",
                        window_number,
                        ":",
                        format_time(
                            pass_dates[indices[0]],
                            local_timezone
                        ),
                        "to",
                        format_time(
                            pass_dates[indices[-1]],
                            local_timezone
                        )
                    )

            else:

                print("NO")

                print(
                    "The satellite is either not illuminated "
                    "or the sky is not dark enough during this pass."
                )

        if nighttime_pass_count == 0:

            print(
                "\nNo nighttime viewing opportunities were "
                "found during the selected date range."
            )
