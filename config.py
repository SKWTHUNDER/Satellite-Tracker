
# NASA SSCWeb API
URL = "https://sscweb.gsfc.nasa.gov/WS/sscr/2/locations"
BASE_URL = URL.rsplit("/", 1)[0]

# SATELLITES TO TRACK
SATELLITES = [
    "ISS",
    "Hubble Space Telescope",
    "Landsat 8"
]

# Possible names and IDs in the NASA observatory catalog
SATELLITE_ALIASES = {
    "ISS": {
        "ids": ["iss"],
        "names": [
            "iss",
            "international space station"
        ]
    },

    "Hubble Space Telescope": {
        "ids": ["hst", "hubble"],
        "names": [
            "hst",
            "hubble",
            "hubble space telescope"
        ]
    },

    "Landsat 8": {
        "ids": ["landsat8", "ldcm"],
        "names": [
            "landsat 8",
            "landsat8",
            "ldcm",
            "landsat data continuity mission"
        ]
    }
}

# COORDINATE SYSTEM
COORDINATE_SYSTEM = "gse"

# DATA RESOLUTION
RESOLUTION_FACTOR = 5

# REQUEST TIMEOUT
REQUEST_TIMEOUT = (15, 180)
