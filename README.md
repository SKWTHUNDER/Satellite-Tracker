# NASA Satellite Pass Predictor

A Python program that retrieves satellite position data from NASA's Satellite Situation Center (SSCWeb), estimates when selected satellites pass above a chosen city, and visualizes their orbital paths in 3D.

The program currently tracks:

- International Space Station (ISS)
- Landsat 8
- Landsat 9

Users select a U.S. time zone, a city in that time zone, and a start and end date. The program converts the selected local dates to UTC before requesting satellite data from NASA SSCWeb.

## What the program does

1. **Collects user input.** The user selects a time zone, city, and date range.
2. **Retrieves satellite data.** The program requests satellite position data from NASA SSCWeb in GEO and GSE coordinate systems. Requests are divided into smaller time chunks to make longer date ranges more manageable.
3. **Analyzes passes.** For each satellite, the program estimates its closest sampled approach to the selected city and identifies passes when it is at least 10 degrees above the local horizon.
4. **Estimates nighttime viewing opportunities.** A pass is flagged as a possible nighttime viewing opportunity when the satellite is above the minimum elevation, the Sun is at least 6 degrees below the city's horizon, and the satellite is estimated to be illuminated by the Sun.
5. **Displays results and a 3D plot.** The terminal shows selected pass details, and a Matplotlib window displays the city marker and satellite trajectories.

The pass report displays up to three passes per satellite. Passes with possible nighttime viewing are prioritized. If fewer than three passes are found, all available passes are shown.

## Repository structure

```text
Satellite-Tracker-main/
├── main.py             # Starts the program and connects the modules
├── config.py           # NASA endpoint, satellite IDs, and analysis settings
├── user_input.py       # Time-zone, city, and date input
├── nasa_fetch.py       # Requests and parses data from NASA SSCWeb
├── analysis.py         # Closest approach, pass, solar, and shadow calculations
├── visualization.py    # 3D Earth and satellite trajectory plot
├── README.md           # Project overview and setup instructions
└── spec_history/       # Dated specifications and prompt-history records
```

## Requirements

- Python 3.9 or newer
- An internet connection to access NASA SSCWeb
- The Python packages listed below

The program uses Python's built-in `zoneinfo` module for time-zone conversion. No separate package is needed for it when using Python 3.9 or newer.

## Setup and installation

### 1. Open the project folder in Terminal

First, download the repository ZIP from GitHub and extract it. GitHub names the extracted folder `Satellite-Tracker-main` when the repository is named `Satellite-Tracker` and the default branch is `main`. The folder name may be different if you rename it or download the project another way.

Navigate to the extracted folder that contains `main.py`. On a Mac, type `cd ` (include the space), drag the extracted `Satellite-Tracker-main` folder from Finder into the Terminal window, and press Enter. If it is in your Downloads folder and you have not renamed it, you can run:

```bash
cd ~/Downloads/Satellite-Tracker-main
```

### 2. Create a virtual environment

Run this once from the project folder:

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 4. Install the required packages

```bash
python -m pip install --upgrade pip
python -m pip install requests pandas numpy matplotlib
```

The required packages are:

| Package | Purpose |
|---|---|
| `requests` | Sends requests to the NASA SSCWeb API |
| `pandas` | Organizes satellite position and time data |
| `numpy` | Performs coordinate, distance, and solar calculations |
| `matplotlib` | Creates the 3D satellite visualization |

## Running the program

From the project folder, with the virtual environment activated, run:

```bash
python main.py
```

`main.py` is the only file the user needs to run. It calls the other modules automatically. The program will prompt for a time zone, city, and date range. Follow the prompts in the terminal.

For later sessions, open Terminal, navigate to the project folder, and activate the environment again before running the program:

```bash
cd /path/to/Satellite-Tracker-main
source .venv/bin/activate
python main.py
```

## Where the data comes from and where it goes

Satellite position data is retrieved from the NASA SSCWeb REST API. The program requests the selected satellites' positions and timestamps in GEO and GSE coordinate systems.

The returned data is parsed by `nasa_fetch.py` into pandas DataFrames. These DataFrames are passed to `analysis.py` and `visualization.py` while the program is running. **The current version does not save the retrieved ephemeris data to a local CSV or other output file.** The results appear in the terminal, and the plot appears in a Matplotlib window. The data is held in memory for that run.

NASA SSCWeb is the source of the satellite position data. The city coordinates come from the city list in `user_input.py`. The program calculates solar altitude and estimates Earth's shadow locally; those two values are not retrieved as fields from the satellite-location request.

## How nighttime visibility is estimated

A satellite pass is considered a *possible* nighttime viewing opportunity when all of these conditions occur at the same sampled time:

- The satellite is at least `MIN_ELEVATION_DEG` above the selected city's horizon (currently 10 degrees).
- The Sun's altitude at the city is at or below `SUN_ALTITUDE_LIMIT` (currently -6 degrees).
- The satellite is estimated to be outside Earth's shadow and therefore illuminated by the Sun.

The solar position is calculated from the timestamp using astronomical equations. Earth's shadow is estimated geometrically using the satellite's position, the calculated Sun direction, and Earth's radius. These are program calculations, not direct NASA SSCWeb outputs.

## Important assumptions and limitations

- Pass rise and set times are approximations based on the available sampled positions. They are not continuous, high-precision event predictions.
- A pass can be missed if the NASA samples are too far apart or if the selected date range has incomplete satellite coverage.
- The nighttime visibility result is an estimate. It does not account for clouds, weather, haze, light pollution, buildings, terrain, or the satellite's actual apparent brightness.
- The Earth-shadow calculation uses a simplified cylindrical shadow model.
- A `YES` means the program found sampled times satisfying its geometric conditions. It does not guarantee that the satellite will be visible to the naked eye.
- A `NO` means the program did not find a sampled time satisfying all conditions. It does not prove that visibility is physically impossible.
- The 3D visualization is intended to make the paths easier to see, not to preserve the exact visual scale between the Earth sphere and satellite orbits. The displayed Earth is intentionally reduced in size.
- The visualization displays a limited segment of each satellite's retrieved trajectory to avoid drawing many overlapping revolutions.

## Data source

NASA Satellite Situation Center (SSCWeb):

https://sscweb.gsfc.nasa.gov/WebServices/REST/

## Project documentation

The `spec_history/` folder records the project's evolving requirements and prompt summaries. The available history was reconstructed from retained project discussions and notes. See `spec_history/README.md` for an explanation of what is and is not a verbatim record.
