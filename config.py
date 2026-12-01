
# NASA SSCWEB API
URL = "https://sscweb.gsfc.nasa.gov/WS/sscr/2/locations"
# Extract the base API URL
BASE_URL = URL.rsplit("/", 1)[0]

# SATELLITES
SATELLITES = {
    "ISS": "iss",
    "Landsat 8": "landsat8",
    "Landsat 9": "landsat9"
}

# COORDINATE SYSTEMS
# Request GSE and GEO coordinates from NASA
COORDINATE_SYSTEMS = "gse,geo"

# DATA SETTINGS
# Use the default data sampling resolution
RESOLUTION_FACTOR = 1
# Split data requests into 14-day intervals
CHUNK_DAYS = 14
# Set connection and read timeouts in seconds
REQUEST_TIMEOUT = (15, 180)

# VIEWING CONDITIONS
# Minimum satellite elevation for viewing
MIN_ELEVATION_DEG = 10
# Maximum Sun elevation for nighttime viewing
SUN_ALTITUDE_LIMIT = -6

# EARTH
# Average Earth radius in kilometers
EARTH_RADIUS_KM = 6371.0
