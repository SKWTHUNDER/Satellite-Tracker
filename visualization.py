
import numpy as np
import matplotlib.pyplot as plt


# ==========================================
# 3D EARTH + SATELLITE TRAJECTORY VISUALIZER
# ==========================================

def visualize_satellites(satellite_tables):

    fig = plt.figure(figsize=(13, 11))
    ax = fig.add_subplot(111, projection="3d")

    # EARTH PARAMETERS
    earth_radius = 6371  # km

    # CREATE SPHERICAL EARTH COORDINATES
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

    # ADD EQUATOR
    theta = np.linspace(0, 2 * np.pi, 200)

    ax.plot(
        earth_radius * np.cos(theta),
        earth_radius * np.sin(theta),
        np.zeros_like(theta),
        color="white",
        linewidth=1.2,
        alpha=0.8
    )

    # PLOT SATELLITE TRAJECTORIES
    for sat_id, df in satellite_tables.items():

        # ORBITAL PATH
        ax.plot(
            df["X"],
            df["Y"],
            df["Z"],
            label=f"{sat_id} Orbit",
            linewidth=2.5
        )

        # STARTING POSITION
        ax.scatter(
            df["X"].iloc[0],
            df["Y"].iloc[0],
            df["Z"].iloc[0],
            s=65,
            marker="o",
            edgecolors="black",
            label=f"{sat_id} Start (Circle)"
        )

        # ENDING POSITION
        ax.scatter(
            df["X"].iloc[-1],
            df["Y"].iloc[-1],
            df["Z"].iloc[-1],
            s=85,
            marker="X",
            edgecolors="black",
            label=f"{sat_id} End (Cross)"
        )

    # COORDINATE AXES
    ax.set_xlabel("X (km)")
    ax.set_ylabel("Y (km)")
    ax.set_zlabel("Z (km)")

    ax.set_title(
        "3D Earth and Satellite Orbital Trajectories",
        fontsize=15,
        pad=20
    )

    # CALCULATE SCALE FROM ALL SATELLITE POSITIONS
    all_x = np.concatenate([
        df["X"].to_numpy()
        for df in satellite_tables.values()
    ])

    all_y = np.concatenate([
        df["Y"].to_numpy()
        for df in satellite_tables.values()
    ])

    all_z = np.concatenate([
        df["Z"].to_numpy()
        for df in satellite_tables.values()
    ])

    max_range = max(
        np.max(np.abs(all_x)),
        np.max(np.abs(all_y)),
        np.max(np.abs(all_z)),
        earth_radius
    ) * 1.08

    # KEEP ALL THREE AXES THE SAME SCALE
    ax.set_xlim(-max_range, max_range)
    ax.set_ylim(-max_range, max_range)
    ax.set_zlim(-max_range, max_range)

    ax.set_box_aspect((1, 1, 1))

    # CAMERA POSITION
    ax.view_init(elev=25, azim=35)

    # LEGEND
    ax.legend(
        loc="upper left",
        fontsize=8
    )

    # SAVE INITIAL SCALE FOR RESET
    initial_limits = (
        ax.get_xlim3d(),
        ax.get_ylim3d(),
        ax.get_zlim3d()
    )

    # INTERACTIVE ZOOM
    def zoom_graph(factor):

        for getter, setter in [
            (ax.get_xlim3d, ax.set_xlim3d),
            (ax.get_ylim3d, ax.set_ylim3d),
            (ax.get_zlim3d, ax.set_zlim3d)
        ]:

            low, high = getter()

            center = (low + high) / 2
            half_width = (high - low) * factor / 2

            setter(
                center - half_width,
                center + half_width
            )

        fig.canvas.draw_idle()

    # MOUSE SCROLL ZOOM
    def on_scroll(event):

        if event.inaxes != ax:
            return

        if event.button == "up":

            zoom_graph(0.8)

        elif event.button == "down":

            zoom_graph(1.25)

    # KEYBOARD CONTROLS
    def on_key(event):

        if event.key in ["+", "="]:

            zoom_graph(0.8)

        elif event.key in ["-", "_"]:

            zoom_graph(1.25)

        elif event.key in ["0", "r"]:

            ax.set_xlim3d(initial_limits[0])
            ax.set_ylim3d(initial_limits[1])
            ax.set_zlim3d(initial_limits[2])

            fig.canvas.draw_idle()

    # CONNECT INTERACTIVE CONTROLS
    fig.canvas.mpl_connect(
        "scroll_event",
        on_scroll
    )

    fig.canvas.mpl_connect(
        "key_press_event",
        on_key
    )

    # GRAPH INSTRUCTIONS
    fig.text(
        0.5,
        0.015,
        "Scroll to zoom | Drag to rotate | + / - to zoom | 0 to reset",
        ha="center",
        fontsize=9
    )

    plt.tight_layout()
    plt.show()
