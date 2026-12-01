import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

from config import EARTH_RADIUS_KM


# Earth's standard gravitational parameter in km^3/s^2.
# Used to estimate each satellite's orbital period with Kepler's equation.
EARTH_MU = 398600.4418


# Creates an interactive 3D visualization of the selected satellite
# trajectories around Earth and marks the user's selected city.
def visualize_satellites(satellite_tables, user_data):

    earth_radius = EARTH_RADIUS_KM

    # Draw Earth at 55% of its actual radius to make the satellite
    # paths easier to distinguish. Satellite coordinates remain unchanged.
    display_earth_radius = earth_radius * 0.55

    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection="3d")

    # DRAW EARTH
    # Generate points on a sphere using spherical coordinates.
    # Plotting these points creates the 3D Earth surface.
    u = np.linspace(0, 2 * np.pi, 100)
    v = np.linspace(0, np.pi, 100)

    x = display_earth_radius * np.outer(
        np.cos(u), np.sin(v)
    )

    y = display_earth_radius * np.outer(
        np.sin(u), np.sin(v)
    )

    z = display_earth_radius * np.outer(
        np.ones(np.size(u)), np.cos(v)
    )

    ax.plot_surface(
        x, y, z,
        cmap="Blues",
        alpha=0.65,
        linewidth=0,
        antialiased=True
    )

    # SELECTED CITY LOCATION
    # Convert the selected city's latitude and longitude into Cartesian
    # X, Y, Z coordinates so its location can be marked on Earth.
    latitude = np.radians(user_data["latitude"])
    longitude = np.radians(user_data["longitude"])

    location_radius = display_earth_radius * 1.015

    city_x = location_radius * np.cos(latitude) * np.cos(longitude)
    city_y = location_radius * np.cos(latitude) * np.sin(longitude)
    city_z = location_radius * np.sin(latitude)

    ax.scatter(
        city_x,
        city_y,
        city_z,
        color="gold",
        marker="*",
        s=180,
        edgecolors="black",
        label=user_data["city"]
    )

    # SATELLITE TRAJECTORIES
    # Give each satellite its own color so the three paths are easy to
    # distinguish in the visualization.
    colors = plt.cm.tab10(
        np.linspace(0, 1, max(len(satellite_tables), 1))
    )

    max_orbit_radius = 0

    # Process each satellite separately.
    for i, (satellite_name, data) in enumerate(
        satellite_tables.items()
    ):

        if data.empty:
            continue

        work = data.copy()

        # Convert timestamps to UTC, remove rows with missing information,
        # and sort the measurements chronologically before plotting.
        work["Time"] = pd.to_datetime(
            work["Time"],
            utc=True,
            errors="coerce"
        )

        required = [
            "Time",
            "GEO_X",
            "GEO_Y",
            "GEO_Z"
        ]

        work = work.dropna(
            subset=required
        )

        work = work.sort_values(
            "Time"
        ).reset_index(drop=True)

        if len(work) < 2:
            continue

        # Extract the satellite's three-dimensional GEO coordinates.
        coordinates = work[
            ["GEO_X", "GEO_Y", "GEO_Z"]
        ].to_numpy(dtype=float)

        # ESTIMATE ORBITAL PERIOD
        # Use the median distance from Earth's center to estimate the
        # orbital period with the simplified two-body form of Kepler's law.
        # This assumes an approximately circular orbit.
        distances = np.linalg.norm(
            coordinates,
            axis=1
        )

        mean_radius = np.median(distances)

        orbital_period = (
            2 * np.pi
            * np.sqrt(mean_radius**3 / EARTH_MU)
        )

        # SELECT ONE ORBITAL REVOLUTION
        # Plot approximately one revolution from the first available
        # measurement instead of the entire date range. This prevents
        # multiple overlapping orbits from making the graph difficult to read.
        start_time = work["Time"].iloc[0]

        end_time = (
            start_time
            + pd.to_timedelta(orbital_period, unit="s")
        )

        orbit_mask = (
            work["Time"] <= end_time
        )

        orbit = work.loc[
            orbit_mask
        ]

        orbit_coordinates = orbit[
            ["GEO_X", "GEO_Y", "GEO_Z"]
        ].to_numpy(dtype=float)

        if len(orbit_coordinates) < 2:
            continue

        satellite_x = orbit_coordinates[:, 0]
        satellite_y = orbit_coordinates[:, 1]
        satellite_z = orbit_coordinates[:, 2]

        # Update the graph boundaries using the actual satellite positions.
        orbit_distances = np.linalg.norm(
            orbit_coordinates,
            axis=1
        )

        max_orbit_radius = max(
            max_orbit_radius,
            np.max(orbit_distances)
        )

        # DRAW ONE SATELLITE PATH
        # Each satellite is represented by one solid, continuous line.
        ax.plot(
            satellite_x,
            satellite_y,
            satellite_z,
            color=colors[i],
            linewidth=2.8,
            linestyle="-",
            label=f"{satellite_name} Path"
        )

        # MARK SATELLITE STARTING POSITION
        # A circle identifies the first position in the displayed orbit.
        ax.scatter(
            satellite_x[0],
            satellite_y[0],
            satellite_z[0],
            color=colors[i],
            marker="o",
            s=75,
            edgecolors="black",
            linewidths=1,
            label=f"{satellite_name} Start"
        )

    # GRAPH BOUNDARIES
    # Keep equal axis limits so the orbital paths are not distorted.
    # The limits use the actual Earth radius even though Earth is drawn smaller.
    max_range = max(
        max_orbit_radius * 1.30,
        earth_radius * 1.30
    )

    ax.set_xlim(-max_range, max_range)
    ax.set_ylim(-max_range, max_range)
    ax.set_zlim(-max_range, max_range)

    ax.set_box_aspect((1, 1, 1))

    # Set the initial viewing angle based on the selected city's longitude.
    ax.view_init(
        elev=25,
        azim=user_data["longitude"] + 45
    )

    # LABELS AND TITLE
    ax.set_xlabel("GEO X (km)")
    ax.set_ylabel("GEO Y (km)")
    ax.set_zlabel("GEO Z (km)")

    ax.set_title(
        f'Satellite Orbits Above {user_data["city"]}',
        fontsize=14,
        pad=20
    )

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.02, 1),
        fontsize=8
    )

    # MOUSE SCROLL ZOOM
    # Allow the user to zoom in and out using the mouse scroll wheel.
    def zoom(event):

        if event.button == "up":
            scale = 0.85
        elif event.button == "down":
            scale = 1.18
        else:
            return

        current_xlim = ax.get_xlim3d()
        current_ylim = ax.get_ylim3d()
        current_zlim = ax.get_zlim3d()

        center_x = sum(current_xlim) / 2
        center_y = sum(current_ylim) / 2
        center_z = sum(current_zlim) / 2

        width_x = (current_xlim[1] - current_xlim[0]) * scale
        width_y = (current_ylim[1] - current_ylim[0]) * scale
        width_z = (current_zlim[1] - current_zlim[0]) * scale

        ax.set_xlim3d(
            center_x - width_x / 2,
            center_x + width_x / 2
        )

        ax.set_ylim3d(
            center_y - width_y / 2,
            center_y + width_y / 2
        )

        ax.set_zlim3d(
            center_z - width_z / 2,
            center_z + width_z / 2
        )

        fig.canvas.draw_idle()

    fig.canvas.mpl_connect("scroll_event", zoom)

    # KEYBOARD ZOOM AND RESET
    # Use + and - to zoom, and 0 to restore the original graph boundaries.
    def keyboard_controls(event):

        current_xlim = ax.get_xlim3d()
        current_ylim = ax.get_ylim3d()
        current_zlim = ax.get_zlim3d()

        if event.key in ["+", "="]:
            scale = 0.8

        elif event.key == "-":
            scale = 1.25

        elif event.key == "0":

            ax.set_xlim(-max_range, max_range)
            ax.set_ylim(-max_range, max_range)
            ax.set_zlim(-max_range, max_range)

            fig.canvas.draw_idle()

            return

        else:
            return

        center_x = sum(current_xlim) / 2
        center_y = sum(current_ylim) / 2
        center_z = sum(current_zlim) / 2

        width_x = (current_xlim[1] - current_xlim[0]) * scale
        width_y = (current_ylim[1] - current_ylim[0]) * scale
        width_z = (current_zlim[1] - current_zlim[0]) * scale

        ax.set_xlim3d(
            center_x - width_x / 2,
            center_x + width_x / 2
        )

        ax.set_ylim3d(
            center_y - width_y / 2,
            center_y + width_y / 2
        )

        ax.set_zlim3d(
            center_z - width_z / 2,
            center_z + width_z / 2
        )

        fig.canvas.draw_idle()

    fig.canvas.mpl_connect(
        "key_press_event",
        keyboard_controls
    )

    # SAVE A CLEAN FIGURE FOR THE PROJECT REPORT.
    # Create a figures folder automatically if it does not already exist.
    plt.tight_layout()

    output_path = (
        Path(__file__).resolve().parent
        / "figures"
        / "satellite_orbits.png"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fig.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    print("Saved figure to:", output_path)

    # Display the interactive visualization.
    plt.show()
