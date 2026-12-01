# Project Direction and Initial Architecture

**Date represented:** November 30, 2026 (based on the available project-planning conversation context)  
**Record status:** Retrospective reconstruction; prompt summary is not verbatim.

## Specification recorded

The project was planned as a Python satellite-pass predictor using NASA SSCWeb as its source of satellite location data. The user would choose a U.S. time zone, select a city from that zone, and enter a start and end date. The program would convert the selected local dates to UTC, retrieve satellite ephemeris data, analyze satellite positions relative to the selected city, and create a 3D visualization.

The design was organized into separate modules so that `main.py` would be the only file a user needed to run:

- `config.py` for API and project settings.
- `user_input.py` for city, time-zone, and date selection.
- `nasa_fetch.py` for NASA requests and response parsing.
- `analysis.py` for pass calculations and reporting.
- `visualization.py` for the 3D plot.
- `main.py` to coordinate the modules.

The project direction retained NASA SSCWeb rather than switching to CelesTrak or Skyfield. The satellite selection evolved during development; the current configuration uses the ISS, Landsat 8, and Landsat 9.

## Prompt summary (paraphrased, not verbatim)

The project-planning requests asked for a modular Python program that uses NASA SSCWeb, accepts a time zone, city, and date range, retrieves satellite positions, analyzes passes over the selected city, and visualizes the trajectories around Earth. The requests also emphasized keeping `main.py` as the single entry point and keeping the source files organized in a GitHub repository.

## Files affected

`main.py`, `config.py`, `user_input.py`, `nasa_fetch.py`, `analysis.py`, and `visualization.py`.

## Verification status

This entry records the intended architecture and requirements. It does not claim that every feature was implemented or tested on this date.
