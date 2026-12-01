
import numpy as np
import pandas as pd

from zoneinfo import ZoneInfo

from config import (
    MIN_ELEVATION_DEG,
    SUN_ALTITUDE_LIMIT
)


EARTH_RADIUS_KM = 6371.0
MAX_PASS_GAP_MINUTES = 10


def observer_position(latitude, longitude):

    # WGS84 EARTH MODEL
    a = 6378.137
    f = 1 / 298.257223563
    e2 = f * (2 - f)

    lat = np.radians(latitude)
    lon = np.radians(longitude)

    N = a / np.sqrt(
        1 - e2 * np.sin(lat)**2
    )

    x = N * np.cos(lat) * np.cos(lon)

    y = N * np.cos(lat) * np.sin(lon)

    z = N * (1 - e2) * np.sin(lat)

    observer = np.array([x, y, z])

    up = np.array([
        np.cos(lat) * np.cos(lon),
        np.cos(lat) * np.sin(lon),
        np.sin(lat)
    ])

    return observer, up


def solar_geometry(times, latitude, longitude):

    # APPROXIMATE SOLAR POSITION
    # Uses UTC timestamps and the selected city longitude.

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

    # SOLAR ANOMALY
    M = np.radians(
        357.52911
        + T * (35999.05029 - 0.0001537 * T)
    )

    eccentricity = (
        0.016708634
        - T * (0.000042037 + 0.0000001267 * T)
    )

    # EQUATION OF CENTER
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

    # SOLAR DECLINATION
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

    declination = np.arcsin(
        np.sin(corrected_obliquity)
        * np.sin(apparent_longitude)
    )

    # EQUATION OF TIME
    y = np.tan(
        corrected_obliquity / 2
    )**2

    equation_of_time = 4 * np.degrees(
        y * np.sin(2 * np.radians(L0))
        - 2 * eccentricity * np.sin(M)
        + 4 * eccentricity * y * np.sin(M)
        * np.cos(2 * np.radians(L0))
        - 0.5 * y**2 * np.sin(4 * np.radians(L0))
        - 1.25 * eccentricity**2 * np.sin(2 * M)
    )

    # LOCAL SOLAR HOUR ANGLE
    utc_minutes = (
        np.mod(seconds, 86400) / 60
    )

    true_solar_minutes = np.mod(
        utc_minutes
        + equation_of_time
        + 4 * longitude,
        1440
    )

    hour_angle = (
        true_solar_minutes / 4 - 180
    )

    # SUN DIRECTION IN EARTH-FIXED GEO COORDINATES
    subsolar_longitude = np.radians(
        longitude - hour_angle
    )

    sun_vectors = np.column_stack((
        np.cos(declination) * np.cos(subsolar_longitude),
        np.cos(declination) * np.sin(subsolar_longitude),
        np.sin(declination)
    ))

    # SOLAR ELEVATION AT SELECTED CITY
    lat = np.radians(latitude)

    up = np.array([
        np.cos(lat) * np.cos(np.radians(longitude)),
        np.cos(lat) * np.sin(np.radians(longitude)),
        np.sin(lat)
    ])

    sun_altitude = np.degrees(
        np.arcsin(
            np.clip(sun_vectors @ up, -1, 1)
        )
    )

    return sun_altitude, sun_vectors


def format_local_time(timestamp, timezone):

    return pd.Timestamp(timestamp).tz_convert(
        timezone
    ).strftime("%a, %b %d, %Y at %I:%M:%S %p %Z")


def analyze_satellites(satellite_tables, user_data):

    print("\n================================")
    print("SATELLITE DISTANCE ANALYSIS")
    print("================================")

    # ORIGINAL EARTH DISTANCE ANALYSIS
    summary = []

    for sat_id, df in satellite_tables.items():

        df["Distance (km)"] = np.sqrt(
            df["X"]**2
            + df["Y"]**2
            + df["Z"]**2
        )

        summary.append({
            "Satellite": sat_id,
            "Samples": len(df),
            "Min Distance (km)": df["Distance (km)"].min(),
            "Max Distance (km)": df["Distance (km)"].max(),
            "Avg Distance (km)": df["Distance (km)"].mean()
        })

    if summary:

        summary_df = pd.DataFrame(summary)

        print(
            summary_df.round(2).to_string(index=False)
        )

    else:

        print("No satellite data available.")

    # CITY INFORMATION
    latitude = user_data["latitude"]
    longitude = user_data["longitude"]

    timezone = ZoneInfo(
        user_data["timezone_name"]
    )

    observer, up = observer_position(
        latitude,
        longitude
    )

    print("\n================================")
    print("LOCAL SATELLITE INFORMATION")
    print("================================")

    print("City:", user_data["city"])
    print("Latitude:", latitude)
    print("Longitude:", longitude)

    # ANALYZE EACH SATELLITE
    for sat_id, original_df in satellite_tables.items():

        print("\n--------------------------------")
        print("SATELLITE:", sat_id.upper())
        print("--------------------------------")

        required_columns = [
            "Time",
            "GEO_X",
            "GEO_Y",
            "GEO_Z"
        ]

        if not all(
            column in original_df.columns
            for column in required_columns
        ):

            print("Cannot calculate local passes.")

            continue

        work = original_df.copy()

        work["Time"] = pd.to_datetime(
            work["Time"],
            utc=True,
            errors="coerce"
        )

        work = work.dropna(
            subset=required_columns
        )

        work = work.reset_index(drop=True)

        if work.empty:

            print("No usable GEO coordinates.")

            continue

        # SATELLITE POSITION IN EARTH-FIXED COORDINATES
        satellite_positions = work[
            ["GEO_X", "GEO_Y", "GEO_Z"]
        ].to_numpy(dtype=float)

        # DISTANCE BETWEEN SATELLITE AND CITY
        relative_positions = (
            satellite_positions - observer
        )

        distances = np.linalg.norm(
            relative_positions,
            axis=1
        )

        work["Distance to City (km)"] = distances

        # SATELLITE ELEVATION ABOVE CITY HORIZON
        vertical_distance = (
            relative_positions @ up
        )

        elevation = np.degrees(
            np.arcsin(
                np.clip(
                    vertical_distance / distances,
                    -1,
                    1
                )
            )
        )

        work["Elevation (degrees)"] = elevation

        # CLOSEST APPROACH DURING ENTIRE DATE RANGE
        closest_index = (
            work["Distance to City (km)"].idxmin()
        )

        closest = work.loc[closest_index]

        print("\nCLOSEST APPROACH DURING DATE RANGE")

        print(
            "Date and time:",
            format_local_time(
                closest["Time"],
                timezone
            )
        )

        print(
            "Distance:",
            round(closest["Distance to City (km)"], 2),
            "km"
        )

        print(
            "Elevation:",
            round(closest["Elevation (degrees)"], 2),
            "degrees"
        )

        # CALCULATE LOCAL SUN POSITION
        sun_altitude, sun_vectors = solar_geometry(
            work["Time"],
            latitude,
            longitude
        )

        work["Sun Elevation (degrees)"] = sun_altitude

        # DETERMINE IF SATELLITE IS SUNLIT
        # This uses an approximate cylindrical Earth shadow.

        projection = np.sum(
            satellite_positions * sun_vectors,
            axis=1
        )

        perpendicular_distance = np.linalg.norm(
            satellite_positions
            - projection[:, None] * sun_vectors,
            axis=1
        )

        in_earth_shadow = (
            (projection < 0)
            & (perpendicular_distance < EARTH_RADIUS_KM)
        )

        sunlit = ~in_earth_shadow

        work["Sunlit"] = sunlit

        # POTENTIAL VIEWING CONDITIONS
        visible = (
            (work["Elevation (degrees)"] >= MIN_ELEVATION_DEG)
            & (work["Sun Elevation (degrees)"] <= SUN_ALTITUDE_LIMIT)
            & work["Sunlit"]
        )

        # FIND CONTINUOUS VIEWING WINDOWS
        visible_indices = np.flatnonzero(
            visible.to_numpy()
        )

        print("\nPOTENTIAL NIGHTTIME VIEWING WINDOWS")

        print(
            "Requirements:",
            MIN_ELEVATION_DEG,
            "degrees elevation or higher, local Sun below",
            SUN_ALTITUDE_LIMIT,
            "degrees, and satellite illuminated."
        )

        if len(visible_indices) == 0:

            print(
                "No potential nighttime viewing windows "
                "were found in the returned samples."
            )

            continue

        # Separate windows if samples are disconnected
        time_ns = pd.DatetimeIndex(
            work["Time"]
        ).asi8

        split_positions = np.where(
            (np.diff(visible_indices) > 1)
            | (
                np.diff(time_ns[visible_indices])
                > MAX_PASS_GAP_MINUTES * 60 * 1e9
            )
        )[0] + 1

        viewing_windows = np.split(
            visible_indices,
            split_positions
        )

        for i, indices in enumerate(viewing_windows, 1):

            pass_data = work.iloc[indices]

            peak = pass_data.loc[
                pass_data["Elevation (degrees)"].idxmax()
            ]

            nearest = pass_data.loc[
                pass_data["Distance to City (km)"].idxmin()
            ]

            print("\nViewing Window", i)

            print(
                "Start:",
                format_local_time(
                    pass_data["Time"].iloc[0],
                    timezone
                )
            )

            print(
                "End:",
                format_local_time(
                    pass_data["Time"].iloc[-1],
                    timezone
                )
            )

            print(
                "Maximum elevation:",
                round(peak["Elevation (degrees)"], 2),
                "degrees"
            )

            print(
                "Highest point time:",
                format_local_time(
                    peak["Time"],
                    timezone
                )
            )

            print(
                "Closest distance during window:",
                round(nearest["Distance to City (km)"], 2),
                "km"
            )

            print(
                "Closest time during window:",
                format_local_time(
                    nearest["Time"],
                    timezone
                )
            )
