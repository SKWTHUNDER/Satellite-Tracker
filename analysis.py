import numpy as np
import pandas as pd

from zoneinfo import ZoneInfo

from config import (
    MIN_ELEVATION_DEG,
    SUN_ALTITUDE_LIMIT,
    EARTH_RADIUS_KM
)


MAX_PASSES_TO_REPORT = 3

# Convert UTC time to the user's local time
def format_local_time(timestamp, timezone):

    return pd.Timestamp(timestamp).tz_convert(
        timezone
    ).strftime("%a, %b %d, %Y at %I:%M:%S %p %Z")

# Convert latitude and longitude into a 3D position
def observer_position(latitude, longitude):

    lat = np.radians(latitude)
    lon = np.radians(longitude)

    up = np.array([
        np.cos(lat) * np.cos(lon),
        np.cos(lat) * np.sin(lon),
        np.sin(lat)
    ])

    observer = EARTH_RADIUS_KM * up

    return observer, up

# Calculate the Sun's position and elevation
def solar_geometry(times, latitude, longitude):

    seconds = (
        pd.DatetimeIndex(times).asi8 / 1e9
    )

    julian_day = (
        seconds / 86400 + 2440587.5
    )

    T = (
        julian_day - 2451545.0
    ) / 36525

    # SOLAR LONGITUDE
    L0 = (
        280.46646
        + T * (36000.76983 + T * 0.0003032)
    ) % 360

    M = np.radians(
        357.52911
        + T * (35999.05029 - 0.0001537 * T)
    )

    eccentricity = (
        0.016708634
        - T * (0.000042037 + 0.0000001267 * T)
    )

    C = (
        np.sin(M) * (
            1.914602 - T * (0.004817 + 0.000014 * T)
        )
        + np.sin(2 * M) * (
            0.019993 - 0.000101 * T
        )
        + np.sin(3 * M) * 0.000289
    )

    true_longitude = L0 + C

    omega = np.radians(
        125.04 - 1934.136 * T
    )

    apparent_longitude = np.radians(
        true_longitude
        - 0.00569
        - 0.00478 * np.sin(omega)
    )

    seconds_obliquity = (
        21.448
        - T * (
            46.815
            + T * (0.00059 - T * 0.001813)
        )
    )

    mean_obliquity = (
        23 + (26 + seconds_obliquity / 60) / 60
    )

    corrected_obliquity = np.radians(
        mean_obliquity + 0.00256 * np.cos(omega)
    )

    # SUN DECLINATION
    declination = np.arcsin(
        np.sin(corrected_obliquity)
        * np.sin(apparent_longitude)
    )

    # EQUATION OF TIME
    y = np.tan(
        corrected_obliquity / 2
    )**2

    L0_rad = np.radians(L0)

    equation_of_time = 4 * np.degrees(
        y * np.sin(2 * L0_rad)
        - 2 * eccentricity * np.sin(M)
        + 4 * eccentricity * y
        * np.sin(M) * np.cos(2 * L0_rad)
        - 0.5 * y**2 * np.sin(4 * L0_rad)
        - 1.25 * eccentricity**2 * np.sin(2 * M)
    )

    # SUBSOLAR LONGITUDE
    utc_minutes = (
        np.mod(seconds, 86400) / 60
    )

    solar_utc_minutes = np.mod(
        utc_minutes + equation_of_time,
        1440
    )

    subsolar_longitude = np.radians(
        (720 - solar_utc_minutes) / 4
    )

    # SUN DIRECTION IN GEO COORDINATES
    sun_vectors = np.column_stack((
        np.cos(declination) * np.cos(subsolar_longitude),
        np.cos(declination) * np.sin(subsolar_longitude),
        np.sin(declination)
    ))

    # SUN ALTITUDE AT CITY
    lat = np.radians(latitude)
    lon = np.radians(longitude)

    up = np.array([
        np.cos(lat) * np.cos(lon),
        np.cos(lat) * np.sin(lon),
        np.sin(lat)
    ])

    sun_altitude = np.degrees(
        np.arcsin(
            np.clip(sun_vectors @ up, -1, 1)
        )
    )

    return sun_altitude, sun_vectors

# Group consecutive data points into passes
def find_groups(mask, times):

    indices = np.flatnonzero(mask)

    if len(indices) == 0:
        return []

    time_ns = pd.DatetimeIndex(times).asi8

    sample_differences = np.diff(time_ns) / 1e9

    positive_differences = sample_differences[
        sample_differences > 0
    ]

    if len(positive_differences):

        typical_interval = np.median(
            positive_differences
        )

    else:

        typical_interval = 60

    max_gap = max(
        typical_interval * 2.5,
        300
    )

    gaps = np.diff(
        time_ns[indices]
    ) / 1e9

    split_points = np.where(
        (np.diff(indices) > 1)
        | (gaps > max_gap)
    )[0] + 1

    return np.split(
        indices,
        split_points
    )

# Select evenly spaced records
def evenly_spaced_records(records, count):

    if count <= 0 or not records:
        return []

    if len(records) <= count:
        return records.copy()

    selected_indices = np.linspace(
        0,
        len(records) - 1,
        count,
        dtype=int
    )

    return [
        records[i]
        for i in selected_indices
    ]

# Select up to three passes and prioritize nighttime viewing
def select_passes_to_report(pass_records):

    if len(pass_records) <= MAX_PASSES_TO_REPORT:
        return pass_records

    # Separate passes with and without nighttime viewing
    nighttime_passes = [
        record for record in pass_records
        if record["night_groups"]
    ]

    daytime_passes = [
        record for record in pass_records
        if not record["night_groups"]
    ]

    # Prioritize nighttime passes
    if len(nighttime_passes) >= MAX_PASSES_TO_REPORT:

        selected = evenly_spaced_records(
            nighttime_passes,
            MAX_PASSES_TO_REPORT
        )

    else:

        selected = nighttime_passes.copy()

        remaining = (
            MAX_PASSES_TO_REPORT - len(selected)
        )

        # Fill remaining spots with daytime passes
        selected.extend(
            evenly_spaced_records(
                daytime_passes,
                remaining
            )
        )

    # Display selected passes chronologically
    selected.sort(
        key=lambda record: record["pass_number"]
    )

    return selected

# Calculate satellite distances, elevation, and viewing opportunities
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

    observer, up = observer_position(
        latitude,
        longitude
    )

    print("City:", user_data["city"])
    print("Latitude:", latitude)
    print("Longitude:", longitude)

    print(
        "Minimum viewing elevation:",
        MIN_ELEVATION_DEG,
        "degrees"
    )

    print(
        "Nighttime solar altitude:",
        SUN_ALTITUDE_LIMIT,
        "degrees"
    )

    # ANALYZE EACH SATELLITE
    for sat_id, original_df in satellite_tables.items():

        print("\n================================")
        print("SATELLITE:", sat_id.upper())
        print("================================")

        work = original_df.copy()

        work["Time"] = pd.to_datetime(
            work["Time"],
            utc=True
        )

        required = [
            "GEO_X",
            "GEO_Y",
            "GEO_Z"
        ]

        if not all(
            column in work.columns
            for column in required
        ):

            print("GEO coordinates unavailable.")

            continue

        work = work.dropna(
            subset=["Time"] + required
        )

        work = work.sort_values(
            "Time"
        ).reset_index(drop=True)

        if work.empty:

            print("No usable data.")

            continue

        # SATELLITE POSITIONS IN GEO COORDINATES
        positions = work[
            ["GEO_X", "GEO_Y", "GEO_Z"]
        ].to_numpy(dtype=float)

        # DISTANCE TO SELECTED CITY
        relative_positions = (
            positions - observer
        )

        distances = np.linalg.norm(
            relative_positions,
            axis=1
        )

        work["Distance to City (km)"] = distances

        # ELEVATION ABOVE THE HORIZON
        vertical_distance = (
            relative_positions @ up
        )

        elevation = np.degrees(
            np.arcsin(
                np.clip(
                    vertical_distance / np.maximum(distances, 1e-12),
                    -1,
                    1
                )
            )
        )

        work["Elevation (degrees)"] = elevation

        # FIND CLOSEST SAMPLED APPROACH
        closest_index = np.argmin(distances)

        closest = work.iloc[closest_index]

        print("\nCLOSEST SAMPLED APPROACH IN DATE RANGE")

        print(
            "Date and time:",
            format_local_time(
                closest["Time"],
                local_timezone
            )
        )

        print(
            "Distance:",
            round(
                closest["Distance to City (km)"],
                2
            ),
            "km"
        )

        print(
            "Elevation:",
            round(
                closest["Elevation (degrees)"],
                2
            ),
            "degrees"
        )

        # SUN POSITION
        sun_altitude, sun_vectors = solar_geometry(
            work["Time"],
            latitude,
            longitude
        )

        work["Sun Elevation (degrees)"] = sun_altitude

        # APPROXIMATE EARTH SHADOW
        projection = np.sum(
            positions * sun_vectors,
            axis=1
        )

        perpendicular_distance = np.linalg.norm(
            positions
            - projection[:, None] * sun_vectors,
            axis=1
        )

        in_shadow = (
            (projection < 0)
            & (perpendicular_distance < EARTH_RADIUS_KM)
        )

        sunlit = ~in_shadow

        work["Sunlit"] = sunlit

        # FIND PASSES ABOVE MINIMUM ELEVATION
        above_horizon = (
            work["Elevation (degrees)"].to_numpy()
            >= MIN_ELEVATION_DEG
        )

        passes = find_groups(
            above_horizon,
            work["Time"]
        )

        print(
            "\nPASSES ABOVE",
            MIN_ELEVATION_DEG,
            "DEGREES"
        )

        if not passes:

            print("No passes above the minimum elevation found.")

            continue

        # COLLECT INFORMATION FOR EVERY PASS
        pass_records = []

        for pass_number, indices in enumerate(
            passes,
            start=1
        ):

            pass_data = work.iloc[indices].copy()

            peak_index = pass_data[
                "Elevation (degrees)"
            ].idxmax()

            peak = work.loc[peak_index]

            closest_pass_index = pass_data[
                "Distance to City (km)"
            ].idxmin()

            closest_pass = work.loc[
                closest_pass_index
            ]

            # CHECK NIGHTTIME VIEWING CONDITIONS
            # The pass already contains only samples above
            # the minimum elevation.
            dark_sky = (
                pass_data["Sun Elevation (degrees)"].to_numpy()
                <= SUN_ALTITUDE_LIMIT
            )

            satellite_sunlit = (
                pass_data["Sunlit"].to_numpy()
            )

            night_visible = (
                dark_sky & satellite_sunlit
            )

            night_groups = find_groups(
                night_visible,
                pass_data["Time"]
            )

            pass_records.append({
                "pass_number": pass_number,
                "pass_data": pass_data,
                "peak": peak,
                "closest_pass": closest_pass,
                "night_groups": night_groups
            })

        # SELECT UP TO THREE PASSES
        nighttime_count = sum(
            bool(record["night_groups"])
            for record in pass_records
        )

        selected_passes = select_passes_to_report(
            pass_records
        )

        print("\nTOTAL PASSES FOUND:", len(pass_records))

        print(
            "PASSES WITH NIGHTTIME VIEWING:",
            nighttime_count
        )

        print(
            "\nSHOWING",
            len(selected_passes),
            "PASSES"
        )

        print(
            "(Nighttime passes are prioritized.)"
        )

        # DISPLAY SELECTED PASSES
        for record in selected_passes:

            pass_number = record["pass_number"]
            pass_data = record["pass_data"]
            peak = record["peak"]
            closest_pass = record["closest_pass"]
            night_groups = record["night_groups"]
            # Check viewing conditions for the current pass
            dark_sky = (
                pass_data["Sun Elevation (degrees)"].to_numpy()
                <= SUN_ALTITUDE_LIMIT
            )

            satellite_sunlit = pass_data["Sunlit"].to_numpy()

            print("\n--------------------------------")
            print("PASS", pass_number)
            print("--------------------------------")

            print(
                "Rise (approx.):",
                format_local_time(
                    pass_data["Time"].iloc[0],
                    local_timezone
                )
            )

            print(
                "Set (approx.):",
                format_local_time(
                    pass_data["Time"].iloc[-1],
                    local_timezone
                )
            )

            print(
                "Maximum elevation:",
                round(
                    peak["Elevation (degrees)"],
                    2
                ),
                "degrees"
            )

            print(
                "Highest point time:",
                format_local_time(
                    peak["Time"],
                    local_timezone
                )
            )

            print(
                "Closest distance during pass:",
                round(
                    closest_pass["Distance to City (km)"],
                    2
                ),
                "km"
            )

            print(
                "Closest time during pass:",
                format_local_time(
                    closest_pass["Time"],
                    local_timezone
                )
            )

            # NIGHTTIME VIEWING RESULT
            print("\nNIGHTTIME VIEWING POSSIBLE:")

            if night_groups:

                print("YES")

                for window_number, group in enumerate(
                    night_groups,
                    start=1
                ):

                    window = pass_data.iloc[group]

                    print(
                        "Viewing window",
                        window_number,
                        ":",
                        format_local_time(
                            window["Time"].iloc[0],
                            local_timezone
                        ),
                        "to",
                        format_local_time(
                            window["Time"].iloc[-1],
                            local_timezone
                        )
                    )

            else:

                print("NO")

                if not np.any(dark_sky):

                    print(
                        "Reason: The sky does not get dark enough "
                        "while the satellite is above the horizon."
                    )

                elif not np.any(satellite_sunlit):

                    print(
                        "Reason: The satellite is in Earth's shadow "
                        "during the sampled pass."
                    )

                else:

                    print(
                        "Reason: The dark-sky and sunlit conditions "
                        "do not overlap during the sampled pass."
                    )

    print("\n================================")
    print("PASS ANALYSIS COMPLETE")
    print("================================")
