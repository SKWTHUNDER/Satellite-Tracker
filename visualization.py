
import numpy as np
import matplotlib.pyplot as plt

from config import EARTH_RADIUS_KM


def visualize_satellites(satellite_tables, user_data):

    fig = plt.figure(figsize=(13, 11))

    ax = fig.add_subplot(
        111,
        projection="3d"
    )

    earth_radius = EARTH_RADIUS_KM

    # CREATE EARTH
    u = np.linspace(0, 2 * np.pi, 100)
    v = np.linspace(0, np.pi, 100)

    x_earth = earth_radius * np.outer(
        np.cos(u),
        np.sin(v)
    )

    y_earth = earth_radius * np.outer(
        np.sin(u),
        np.sin(v)
    )

    z_earth = earth_radius * np.outer(
        np.ones(np.size(u)),
        np.cos(v)
    )

    # DRAW EARTH
    ax.plot_surface(
        x_earth,
        y_earth,
        z_earth,
        color="royalblue",
        alpha=0.85,
        edgecolor="none",
        shade=True
    )

    # EQUATOR
    theta = np.linspace(
        0,
        2 * np.pi,
        200
    )

    ax.plot(
        earth_radius * np.cos(theta),
        earth_radius * np.sin(theta),
        np.zeros_like(theta),
        color="white",
        linewidth=1.2,
        alpha=0.8
    )

    # PLOT SATELLITE TRAJECTORIES
    all_positions = []

    for sat_id, df in satellite_tables.items():

        positions = df[
            ["GEO_X", "GEO_Y", "GEO_Z"]
        ].to_numpy(dtype=float)

        all_positions.append(positions)

        # SATELLITE ORBITAL PATH
        ax.plot(
            df["GEO_X"],
            df["GEO_Y"],
            df["GEO_Z"],
            label=f"{sat_id} Orbit",
            linewidth=2.5
        )

        # STARTING POSITION
        ax.scatter(
            df["GEO_X"].iloc[0],
            df["GEO_Y"].iloc[0],
            df["GEO_Z"].iloc[0],
            s=65,
            marker="o",
            edgecolors="black",
            label=f"{sat_id} Start (Circle)"
        )

        # ENDING POSITION
        ax.scatter(
            df["GEO_X"].iloc[-1],
            df["GEO_Y"].iloc[-1],
            df["GEO_Z"].iloc[-1],
            s=85,
            marker="X",
            edgecolors="black",
            label=f"{sat_id} End (Cross)"
        )

    # SELECTED CITY MARKER
    lat = np.radians(
        user_data["latitude"]
    )

    lon = np.radians(
        user_data["longitude"]
    )

    location_radius = earth_radius * 1.015

    location_x = (
        location_radius
        * np.cos(lat)
        * np.cos(lon)
    )

    location_y = (
        location_radius
        * np.cos(lat)
        * np.sin(lon)
    )

    location_z = (
        location_radius
        * np.sin(lat)
    )

    ax.scatter(
        location_x,
        location_y,
        location_z,
        color="gold",
        edgecolors="black",
        marker="*",
        s=220,
        depthshade=False,
        label=f"Selected Location: {user_data['city']}"
    )

    # AXIS LABELS
    ax.set_xlabel("X (km)")
    ax.set_ylabel("Y (km)")
    ax.set_zlabel("Z (km)")

    ax.set_title(
        "3D Earth and Satellite Orbital Trajectories",
        fontsize=15,
        pad=20
    )

    # CALCULATE SCALE TO SHOW ALL ORBITAL ARCS
    all_positions = np.vstack(all_positions)

    max_orbit_radius = np.nanmax(
        np.linalg.norm(all_positions, axis=1)
    )

    max_range = max(
        max_orbit_radius * 1.30,
        earth_radius * 1.30
    )

    ax.set_xlim(-max_range, max_range)
    ax.set_ylim(-max_range, max_range)
    ax.set_zlim(-max_range, max_range)

    ax.set_box_aspect((1, 1, 1))

    # CAMERA POSITION
    city_azimuth = np.degrees(
        np.arctan2(
            location_y,
            location_x
        )
    )

    ax.view_init(
        elev=25,
        azim=city_azimuth
    )

    # LEGEND
    ax.legend(
        loc="upper left",
        fontsize=8
    )

    # INTERACTIVE ZOOM
    current_range = [max_range]

    def zoom_graph(factor):

        current_range[0] *= factor

        ax.set_xlim(
            -current_range[0],
            current_range[0]
        )

        ax.set_ylim(
            -current_range[0],
            current_range[0]
        )

        ax.set_zlim(
            -current_range[0],
            current_range[0]
        )

        fig.canvas.draw_idle()

    # MOUSE SCROLL
    def on_scroll(event):

        if event.inaxes != ax:
            return

        if event.button == "up":

            zoom_graph(0.85)

        elif event.button == "down":

            zoom_graph(1.18)

    # KEYBOARD CONTROLS
    def on_key(event):

        if event.key in ["+", "="]:

            zoom_graph(0.85)

        elif event.key in ["-", "_"]:

            zoom_graph(1.18)

        elif event.key in ["0", "r"]:

            current_range[0] = max_range

            ax.set_xlim(-max_range, max_range)
            ax.set_ylim(-max_range, max_range)
            ax.set_zlim(-max_range, max_range)

            fig.canvas.draw_idle()

    fig.canvas.mpl_connect(
        "scroll_event",
        on_scroll
    )

    fig.canvas.mpl_connect(
        "key_press_event",
        on_key
    )

    fig.text(
        0.5,
        0.015,
        "Scroll to zoom | Drag to rotate | + / - to zoom | 0 to reset",
        ha="center",
        fontsize=9
    )

    plt.tight_layout()
    plt.show()
