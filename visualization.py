import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from config import EARTH_RADIUS_KM


EARTH_MU = 398600.4418


def visualize_satellites(satellite_tables, user_data):

    earth_radius = EARTH_RADIUS_KM
    display_earth_radius = earth_radius * 0.55

    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection="3d")

    # DRAW EARTH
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
    colors = plt.cm.tab10(
        np.linspace(0, 1, max(len(satellite_tables), 1))
    )

    max_orbit_radius = 0

    for i, (satellite_name, data) in enumerate(
        satellite_tables.items()
    ):

        if data.empty:
            continue

        work = data.copy()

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

        # SATELLITE POSITIONS
        coordinates = work[
            ["GEO_X", "GEO_Y", "GEO_Z"]
        ].to_numpy(dtype=float)

        # ESTIMATE ORBITAL PERIOD
        distances = np.linalg.norm(
            coordinates,
            axis=1
        )

        mean_radius = np.median(distances)

        orbital_period = (
            2 * np.pi
            * np.sqrt(mean_radius**3 / EARTH_MU)
        )

        # SELECT ONLY ONE ORBITAL REVOLUTION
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

        # UPDATE GRAPH BOUNDARIES
        orbit_distances = np.linalg.norm(
            orbit_coordinates,
            axis=1
        )

        max_orbit_radius = max(
            max_orbit_radius,
            np.max(orbit_distances)
        )

        # DRAW ONE SATELLITE PATH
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
    max_range = max(
        max_orbit_radius * 1.30,
        earth_radius * 1.30
    )

    ax.set_xlim(-max_range, max_range)
    ax.set_ylim(-max_range, max_range)
    ax.set_zlim(-max_range, max_range)

    ax.set_box_aspect((1, 1, 1))

    # VIEWING ANGLE
    ax.view_init(
        elev=25,
        azim=user_data["longitude"] + 45
    )

    # LABELS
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

    plt.tight_layout()
    plt.show()
