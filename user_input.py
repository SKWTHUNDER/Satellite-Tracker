
from datetime import datetime, time
from zoneinfo import ZoneInfo

CITIES = {
    "Eastern": {
        "New York": (40.7128, -74.0060),
        "Boston": (42.3601, -71.0589),
        "Philadelphia": (39.9526, -75.1652),
        "Atlanta": (33.7490, -84.3880),
        "Miami": (25.7617, -80.1918)
    },

    "Central": {
        "Chicago": (41.8781, -87.6298),
        "Dallas": (32.7767, -96.7970),
        "Houston": (29.7604, -95.3698),
        "Minneapolis": (44.9778, -93.2650),
        "New Orleans": (29.9511, -90.0715)
    },

    "Mountain": {
        "Denver": (39.7392, -104.9903),
        "Salt Lake City": (40.7608, -111.8910),
        "Albuquerque": (35.0844, -106.6504),
        "Boise": (43.6150, -116.2023),
        "Cheyenne": (41.1400, -104.8202)
    },

    "Pacific": {
        "Los Angeles": (34.0522, -118.2437),
        "San Francisco": (37.7749, -122.4194),
        "Seattle": (47.6062, -122.3321),
        "Portland": (45.5152, -122.6784),
        "San Diego": (32.7157, -117.1611)
    },

    "Alaska": {
        "Anchorage": (61.2181, -149.9003),
        "Fairbanks": (64.8378, -147.7164),
        "Juneau": (58.3019, -134.4197),
        "Wasilla": (61.5814, -149.4394),
        "Sitka": (57.0531, -135.3300)
    },

    "Hawaii": {
        "Honolulu": (21.3099, -157.8581),
        "Hilo": (19.7297, -155.0900),
        "Kailua-Kona": (19.6400, -155.9969),
        "Kahului": (20.8893, -156.4729),
        "Lihue": (21.9811, -159.3711)
    }
}

TIME_ZONES = {
    "Eastern": "America/New_York",
    "Central": "America/Chicago",
    "Mountain": "America/Denver",
    "Pacific": "America/Los_Angeles",
    "Alaska": "America/Anchorage",
    "Hawaii": "Pacific/Honolulu"
}


def get_user_inputs():

    print("================================")
    print("     NASA SATELLITE TRACKER")
    print("================================")

    # Select time zone
    zones = list(TIME_ZONES.keys())

    print("\nSelect your US time zone:")

    for i, zone in enumerate(zones, 1):
        print(i, "-", zone)

    while True:
        try:
            choice = int(input("\nEnter number: "))

            if 1 <= choice <= len(zones):
                selected_zone = zones[choice - 1]
                break

        except ValueError:
            pass

        print("Please enter a valid number.")

    # Select city
    cities = list(CITIES[selected_zone].keys())

    print("\nSelect your city:")

    for i, city in enumerate(cities, 1):
        print(i, "-", city)

    while True:
        try:
            choice = int(input("\nEnter number: "))

            if 1 <= choice <= len(cities):
                selected_city = cities[choice - 1]
                break

        except ValueError:
            pass

        print("Please enter a valid number.")

    # Retrieve coordinates
    latitude, longitude = CITIES[selected_zone][selected_city]

    # Get selected time zone
    local_timezone = ZoneInfo(TIME_ZONES[selected_zone])

    # Get start and end dates
    while True:
        try:
            start_date = datetime.strptime(
                input("\nEnter start date (YYYY-MM-DD): ").strip(),
                "%Y-%m-%d"
            ).date()

            end_date = datetime.strptime(
                input("Enter end date (YYYY-MM-DD): ").strip(),
                "%Y-%m-%d"
            ).date()

            if end_date < start_date:
                print("End date must be after start date.")
                continue

            break

        except ValueError:
            print("Please enter valid dates.")

    # Convert local dates to UTC
    local_start = datetime.combine(
        start_date,
        time.min,
        tzinfo=local_timezone
    )

    local_end = datetime.combine(
        end_date,
        time.max,
        tzinfo=local_timezone
    )

    utc_start = local_start.astimezone(ZoneInfo("UTC"))
    utc_end = local_end.astimezone(ZoneInfo("UTC"))

    print("\n================================")
    print("USER SELECTION")
    print("================================")

    print("City:", selected_city)
    print("Time zone:", selected_zone)
    print("Latitude:", latitude)
    print("Longitude:", longitude)
    print("Start:", utc_start)
    print("End:", utc_end)

       return {
        "city": selected_city,
        "timezone": selected_zone,
        "timezone_name": TIME_ZONES[selected_zone],
        "latitude": latitude,
        "longitude": longitude,
        "start_time": utc_start,
        "end_time": utc_end
    }
