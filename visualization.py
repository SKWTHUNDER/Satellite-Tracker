import numpy as np
import matplotlib.pyplot as plt

from config import EARTH_RADIUS_KM


def visualize_satellites(satellite_tables, user_data):

    earth_radius = EARTH_RADIUS_KM
    display_earth_radius = earth_radius * 0.55

    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection="3d")

    # Draw Earth
    u = np.linspace(0, 2 * np.pi, 100)
    v = np.linspace(0, np.pi, 100)

    x = display_earth_radius * np.outer(np.cos(u), np.sin(v))
    y = display_earth_radius * np.outer(np.sin(u), np.sin(v))
    z = display_earth_radius * np.outer(np.ones(np.size(u)), np.cos(v))

    ax.plot_surface(
        x, y, z,
        cmap="Blues",
        alpha=0.75,
        linewidth=0.2,
        antialiased=True
    )

    # Draw equator
    equator_x = display_earth_radius * np.cos(u)
    equator_y = display_earth_radius * np.sin(u)
    equator_z = np.zeros_like(u)

    ax.plot(
        equator_x,
        equator_y,
        equator_z,
        color="white",
        linestyle="--",
        linewidth=0.8,
        label="Equator"
    )

    # Calculate city position on Earth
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
        label=f'{user_data["city"]} (Selected Location)'
    )

    # Plot satellite trajectories
    colors = plt.cm.tab10(np.linspace(0, 1, max(len(satellite_tables), 1)))
    max_orbit_radius = 0

    for i, (satellite_name, data) in enumerate(satellite_tables.items()):

        if data.empty:
            continue

        coordinates = data[["GEO_X", "GEO_Y", "GEO_Z"]].to_numpy(
            dtype=float
        )

        valid_rows = np.all(np.isfinite(coordinates), axis=1)
        coordinates = coordinates[valid_rows]

        if len(coordinates) == 0:
            continue

        satellite_x = coordinates[:, 0]
        satellite_y = coordinates[:, 1]
        satellite_z = coordinates[:, 2]

        # Find the maximum orbital distance for graph boundaries
        distances = np.sqrt(
            satellite_x**2 + satellite_y**2 + satellite_z**2
        )

        max_orbit_radius = max(max_orbit_radius, np.max(distances))

        # Plot satellite trajectory
        ax.plot(
            satellite_x,
            satellite_y,
            satellite_z,
            color=colors[i],
            linewidth=1.8,
            label=f"{satellite_name} Orbit"
        )

        # Mark starting position with a circle
        ax.scatter(
            satellite_x[0],
            satellite_y[0],
            satellite_z[0],
            color=colors[i],
            marker="o",
            s=55,
            edgecolors="black",
            label=f"{satellite_name} Start (Circle)"
        )

        # Mark ending position with an X
        ax.scatter(
            satellite_x[-1],
            satellite_y[-1],
            satellite_z[-1],
            color=colors[i],
            marker="x",
            s=75,
            linewidths=2,
            label=f"{satellite_name} End (Cross)"
        )

    # Keep graph boundaries based on the actual satellite positions
    max_range = max(
        max_orbit_radius * 1.30,
        earth_radius * 1.30
    )

    ax.set_xlim(-max_range, max_range)
    ax.set_ylim(-max_range, max_range)
    ax.set_zlim(-max_range, max_range)

    ax.set_box_aspect((1, 1, 1))

    # Set viewing angle toward selected city
    ax.view_init(
        elev=25,
        azim=user_data["longitude"] + 45
    )

    # Labels and title
    ax.set_xlabel("GEO X (km)")
    ax.set_ylabel("GEO Y (km)")
    ax.set_zlabel("GEO Z (km)")

    ax.set_title(
        f'Satellite Trajectories Above {user_data["city"]}',
        fontsize=14,
        pad=20
    )

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.02, 1),
        fontsize=8
    )

    # Interactive zoom using mouse scroll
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

    # Keyboard zoom controls and reset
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

    fig.canvas.mpl_connect("key_press_event", keyboard_controls)

    plt.tight_layout()
    plt.show()
