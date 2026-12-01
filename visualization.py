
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

    # Create spherical Earth coordinates
    u = np.linspace(0, 2 * np.pi, 100)
    v = np.linspace(0, np.pi, 100)

    x_earth = earth_radius * np.outer(np.cos(u), np.sin(v))
    y_earth = earth_radius * np.outer(np.sin(u), np.sin(v))
    z_earth = earth_radius * np.outer(np.ones(np.size(u)), np.cos(v))

    # Draw Earth
    ax.plot_surface(
        x_earth,
        y_earth,
        z_earth,
        color="royalblue",
        alpha=0.85,
        edgecolor="none",
        shade=True
    )

    # Add a subtle equator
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

        # Satellite orbital path
        ax.plot(
            df["X"],
            df["Y"],
            df["Z"],
            label=sat_id,
            linewidth=2.5
        )

        # Starting position
        ax.scatter(
            df["X"].iloc[0],
            df["Y"].iloc[0],
            df["Z"].iloc[0],
            s=65,
            marker="o",
            edgecolors="black",
            label=f"{sat_id} Start"
        )

        # Ending position
        ax.scatter(
            df["X"].iloc[-1],
            df["Y"].iloc[-1],
            df["Z"].iloc[-1],
            s=65,
            marker="X",
            edgecolors="black"
        )

    # COORDINATE AXES
    ax.set_xlabel("X (km)")
    ax.set_ylabel("Y (km)")
    ax.set_zlabel("Z (km)")

    ax.set_title(
        "3D Earth and NASA Satellite Orbital Trajectories",
        fontsize=15,
        pad=20
    )

    # MAKE EARTH AND ORBITS PROPERLY SCALED
    all_x = np.concatenate([
        df["X"].to_numpy() for df in satellite_tables.values()
    ])

    all_y = np.concatenate([
        df["Y"].to_numpy() for df in satellite_tables.values()
    ])

    all_z = np.concatenate([
        df["Z"].to_numpy() for df in satellite_tables.values()
    ])

    max_range = max(
        np.max(np.abs(all_x)),
        np.max(np.abs(all_y)),
        np.max(np.abs(all_z)),
        earth_radius
    ) * 1.15

    ax.set_xlim(-max_range, max_range)
    ax.set_ylim(-max_range, max_range)
    ax.set_zlim(-max_range, max_range)

    ax.set_box_aspect((1, 1, 1))

    # CAMERA POSITION
    ax.view_init(elev=25, azim=35)

    ax.legend(loc="upper left", fontsize=8)

    plt.tight_layout()
    plt.show()
