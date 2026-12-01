
# NASA SSCWEB API
URL = "https://sscweb.gsfc.nasa.gov/WS/sscr/2/locations"
BASE_URL = URL.rsplit("/", 1)[0]

# SATELLITES
SATELLITES = {
    "ISS": "iss",
    "Landsat 8": "landsat8",
    "Landsat 9": "landsat9"
}

# COORDINATE SYSTEMS
COORDINATE_SYSTEMS = "gse,geo"

# DATA SETTINGS
RESOLUTION_FACTOR = 1
CHUNK_DAYS = 14
REQUEST_TIMEOUT = (15, 180)

# VIEWING CONDITIONS
MIN_ELEVATION_DEG = 10
SUN_ALTITUDE_LIMIT = -6

# EARTH
EARTH_RADIUS_KM = 6371.0
