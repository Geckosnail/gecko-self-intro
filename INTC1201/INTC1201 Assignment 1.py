

import subprocess
import sys
try:
    import numpy as np
except ImportError:
    print("Numpy not found. Installing now...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy"])
    import numpy as np
    print("Numpy successfully installed!")
try:
    import matplotlib.pyplot as plt
except ImportError:
    print("Matplotlib not found. Installing now...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "matplotlib"])
    import matplotlib.pyplot as plt
    print("Matplotlib successfully installed!")
from matplotlib.animation import FuncAnimation
import importlib
from matplotlib.animation import FFMpegWriter
from matplotlib.colors import LinearSegmentedColormap




# ======================================================
# 1. Point set generation functions
# ======================================================
def create_sun_dots(base_r=0.4):
    """Create sun sphere points. Returns point coords and distance from center (for gradient)."""
    points = []
    radii = []
    theta_values = np.linspace(0, 2 * np.pi, 34)
    phi_values = np.linspace(0, np.pi, 12)
    for theta in theta_values:
        for phi in phi_values:
            x = base_r * np.sin(phi) * np.cos(theta)
            y = base_r * np.sin(phi) * np.sin(theta)
            z = base_r * np.cos(phi)
            points.append([x, y, z])
            radii.append(np.sqrt(x**2 + y**2 + z**2))
    return np.array(points).T, np.array(radii)




def transform_points(A, b, points):
    """Linear transformation x' = A @ x + b"""
    return A @ points + b.reshape(3, 1)




def make_projection_matrix(light_dir, floor_z=0.0):
    """
    Build a 3x3 parallel-light projection matrix that projects points
    onto the plane z = floor_z.
    light_dir is the light direction (from sun toward scene, unit vector).


    Derivation:
        Point p moves along direction d: p + s*d
        Find s such that z coordinate = floor_z:
            p_z + s*d_z = floor_z
            s = (floor_z - p_z) / d_z
        Projected point:
            p'_x = p_x + (floor_z - p_z)/d_z * d_x
            p'_y = p_y + (floor_z - p_z)/d_z * d_y
            p'_z = floor_z


        Written in matrix form P (acting on points, no translation):
            P = [ 1   0   -d_x/d_z ]
                [ 0   1   -d_y/d_z ]
                [ 0   0      0      ]
        Then handle the floor_z translation (if floor_z != 0).
    """
    d = np.asarray(light_dir, dtype=float)
    d = d / np.linalg.norm(d)
    dx, dy, dz = d


    if abs(dz) < 1e-9:
        dz = 1e-9


    # Basic projection matrix (project onto z = 0)
    P = np.array([
        [1.0, 0.0, -dx / dz],
        [0.0, 1.0, -dy / dz],
        [0.0, 0.0,  0.0     ]
    ])


    # If floor_z != 0, add translation correction
    # p' = P @ p + [0, 0, floor_z]^T
    T_offset = np.array([0.0, 0.0, floor_z])


    return P, T_offset




# ======================================================
# 2. Build object points and size parameters
# ======================================================
# Solar panel size parameters
PANEL_HALF_LENGTH = 1.2   # Panel half-length (x direction)
PANEL_HALF_WIDTH = 0.8    # Panel half-width (y direction)


# Stand height (from floor to pivot center)
STAND_HEIGHT = 1.2




def create_solar_panel_dots(n=24, half_length=PANEL_HALF_LENGTH, half_width=PANEL_HALF_WIDTH):
    """Flat rectangular solar panel, original normal faces +Z. Returns point coords and local coords."""
    points = []
    local_xs = []
    local_ys = []
    xs = np.linspace(-half_length, half_length, n)
    ys = np.linspace(-half_width, half_width, n)
    for x in xs:
        for y in ys:
            points.append([x, y, 0.0])
            local_xs.append(x)
            local_ys.append(y)
    return np.array(points).T, np.array(local_xs), np.array(local_ys)




panel_points_origin, panel_local_x, panel_local_y = create_solar_panel_dots()


# Sun unit sphere (radius 1, used as the base for the scale matrix)
sun_points_unit, _ = create_sun_dots(base_r=1.0)


# Pivot center (panel center) height in world coordinates
PIVOT_HEIGHT = STAND_HEIGHT


# Stand top positions in world coordinates (fixed, never move)
STAND_TOP_LEFT = np.array([0.0, -PANEL_HALF_WIDTH, PIVOT_HEIGHT])
STAND_TOP_RIGHT = np.array([0.0, +PANEL_HALF_WIDTH, PIVOT_HEIGHT])


# Stand bottom positions in world coordinates (on the floor)
STAND_BOTTOM_LEFT = np.array([0.0, -PANEL_HALF_WIDTH, 0.0])
STAND_BOTTOM_RIGHT = np.array([0.0, +PANEL_HALF_WIDTH, 0.0])


panel_normal_original = np.array([0, 0, 1])




# ======================================================
# 3. Sun orbit parameters
# ======================================================
SUN_ORBIT_RADIUS = 4        # Orbit radius
SUN_START_HEIGHT = 3.0      # Sun start height (z)
SUN_END_HEIGHT = 3.0        # Sun end height (z)
SUN_PEAK_HEIGHT = 6.0       # Sun peak height (z)




def get_sun_position(t):
    """Compute sun position from parameter t (0~1)"""
    sun_x = SUN_ORBIT_RADIUS * (1 - 2 * t)
    sun_z = (
        SUN_START_HEIGHT
        + (SUN_END_HEIGHT - SUN_START_HEIGHT) * t
        + (SUN_PEAK_HEIGHT - (SUN_START_HEIGHT + SUN_END_HEIGHT) / 2) * 4 * t * (1 - t)
    )
    return sun_x, sun_z




# ======================================================
# 4. Sun scaling parameters
# ======================================================
SUN_BASE_RADIUS = 0.1        # Sun base radius
SUN_PULSE_AMPLITUDE = 0.03   # Pulse amplitude (scale size)
SUN_PULSE_CYCLES = 9         # Number of pulses in the whole animation




# ======================================================
# 5. Dynamic viewpoint parameters (slow continuous rotation)
# ======================================================
VIEW_ELEV = 22               # Elevation (fixed)
VIEW_AZIM_START = 45         # Starting azimuth
VIEW_AZIM_TOTAL_DEG = 60     # Total azimuth rotation over the whole animation (degrees)




# ======================================================
# 6. Scene range parameters
# ======================================================
SCENE_RANGE = 6.0            # Shared range for all three axes (-6 ~ +6)


# Floor parameters
FLOOR_HALF_SIZE = 6.0        # Floor half-size
FLOOR_GRID_STEP = 0.5        # Floor grid spacing
FLOOR_COLOR = (0.90, 0.87, 0.80)   # Floor base color (beige)
FLOOR_GRID_COLOR = "#B0A78E"       # Grid line color




# ======================================================
# 7. Color settings
# ======================================================
# Sun gradient colormap: bright yellow center -> orange-red edge
sun_cmap = LinearSegmentedColormap.from_list(
    "sun_gradient",
    ["#FFEE55", "#FFD426", "#FFA500", "#FF6A00", "#E84000"]
)


sun_points_template, _ = create_sun_dots(base_r=1.0)
sun_color_vals = (sun_points_template[2] * 0.5 + 0.5) * 0.7 + \
                 (sun_points_template[0] * 0.5 + 0.5) * 0.3
sun_color_vals = np.clip(sun_color_vals, 0, 1)
sun_colors = sun_cmap(sun_color_vals)


# Solar panel gradient colormap: dark blue -> bright blue
panel_cmap = LinearSegmentedColormap.from_list(
    "panel_gradient",
    ["#0A2A5E", "#114A9E", "#1E6FD9", "#4A9EF0", "#8FC8FF"]
)


panel_color_vals = (panel_local_y - (-PANEL_HALF_WIDTH)) / (2 * PANEL_HALF_WIDTH)
panel_colors = panel_cmap(panel_color_vals)


# Grid lines: use fractions to decide
GRID_DIVISIONS_X = 6
GRID_DIVISIONS_Y = 4
frac_x = (panel_local_x - (-PANEL_HALF_LENGTH)) / (2 * PANEL_HALF_LENGTH) * GRID_DIVISIONS_X
frac_y = (panel_local_y - (-PANEL_HALF_WIDTH)) / (2 * PANEL_HALF_WIDTH) * GRID_DIVISIONS_Y
is_grid_line = (
    (np.abs(frac_x - np.round(frac_x)) < 0.08) |
    (np.abs(frac_y - np.round(frac_y)) < 0.08)
)


panel_colors = panel_colors.copy()
for i in range(len(panel_colors)):
    if is_grid_line[i]:
        panel_colors[i] = [0.05, 0.12, 0.28, 1.0]




# ======================================================
# 8. Plot setup
# ======================================================
fig = plt.figure(figsize=(14, 10))
ax = fig.add_subplot(111, projection="3d")


ax.computed_zorder = False


# ---- Floor (bottom layer, zorder=0) ----
floor_x = np.linspace(-FLOOR_HALF_SIZE, FLOOR_HALF_SIZE, 2)
floor_y = np.linspace(-FLOOR_HALF_SIZE, FLOOR_HALF_SIZE, 2)
floor_X, floor_Y = np.meshgrid(floor_x, floor_y)
floor_Z = np.zeros_like(floor_X)
ax.plot_surface(floor_X, floor_Y, floor_Z,
                color=FLOOR_COLOR, alpha=1.0,
                edgecolor="none", shade=False,
                antialiased=False, zorder=0)


# Floor grid lines (zorder=1)
grid_vals = np.arange(-FLOOR_HALF_SIZE, FLOOR_HALF_SIZE + 1e-9, FLOOR_GRID_STEP)
for gx in grid_vals:
    ax.plot([gx, gx], [-FLOOR_HALF_SIZE, FLOOR_HALF_SIZE], [0, 0],
            color=FLOOR_GRID_COLOR, lw=0.6, alpha=0.8, zorder=1)
for gy in grid_vals:
    ax.plot([-FLOOR_HALF_SIZE, FLOOR_HALF_SIZE], [gy, gy], [0, 0],
            color=FLOOR_GRID_COLOR, lw=0.6, alpha=0.8, zorder=1)


# ---- Shadows (zorder=2) ----
panel_shadow = ax.scatter([], [], [], s=14, c="#3A3A3A", alpha=0.45,
                          zorder=2, label="Shadow")
stand_left_shadow, = ax.plot([], [], [], color="#3A3A3A", lw=4, alpha=0.35, zorder=2)
stand_right_shadow, = ax.plot([], [], [], color="#3A3A3A", lw=4, alpha=0.35, zorder=2)


# ---- Stands (zorder=10) ----
stand_left_line, = ax.plot([], [], [], color="#333333", lw=6, alpha=0.95,
                            label="Stand", zorder=10)
stand_right_line, = ax.plot([], [], [], color="#333333", lw=6, alpha=0.95, zorder=10)


# ---- Solar panel (zorder=20) ----
solar_panel = ax.scatter([], [], [], s=18, alpha=0.9, label="Solar Panel", zorder=20)


# ---- Sun (zorder=30, top layer) ----
sun = ax.scatter([], [], [], s=35, alpha=0.95, label="Sun", zorder=30)


sun.set_color(sun_colors)
solar_panel.set_color(panel_colors)


ax.set_axis_off()


# Same range on all three axes (keeps the sun a perfect circle)
ax.set_xlim(-SCENE_RANGE, SCENE_RANGE)
ax.set_ylim(-SCENE_RANGE, SCENE_RANGE)
ax.set_zlim(-SCENE_RANGE, SCENE_RANGE)
ax.set_box_aspect([1, 1, 1])


ax.view_init(elev=VIEW_ELEV, azim=VIEW_AZIM_START)
ax.legend(loc="upper right")


info_text = ax.text2D(0.02, 0.98, "", transform=ax.transAxes,
                      fontsize=9, family="monospace", verticalalignment="top")


matrix_text = ax.text2D(0.72, 0.58, "", transform=ax.transAxes,
                        fontsize=9, family="monospace", verticalalignment="top",
                        bbox=dict(boxstyle="round,pad=0.5", facecolor="#F8F8F8",
                                  edgecolor="#888888", alpha=0.95))




def format_matrix(M, name):
    """Format a 3x3 matrix into a readable string"""
    lines = [f"{name} ="]
    for row in M:
        lines.append(f"  [ {row[0]:7.3f}  {row[1]:7.3f}  {row[2]:7.3f} ]")
    return "\n".join(lines)




def format_vector(v, name):
    """Format a vector into a readable string"""
    return f"{name} = [ {v[0]:+6.3f}  {v[1]:+6.3f}  {v[2]:+6.3f} ]^T"




# ======================================================
# 9. Animation parameters
# ======================================================
total_frames = 720
OUTPUT_FPS = 60
PREVIEW_INTERVAL_MS = 1000 / OUTPUT_FPS


MATRIX_UPDATE_INTERVAL = 5
VIEW_UPDATE_INTERVAL = 3


SUN_PULSE_FREQ = 2 * np.pi * SUN_PULSE_CYCLES / total_frames




def update(frame):
    t = frame / (total_frames - 1)


    # ========== Dynamic viewpoint ==========
    if frame % VIEW_UPDATE_INTERVAL == 0:
        azim = VIEW_AZIM_START + VIEW_AZIM_TOTAL_DEG * t
        ax.view_init(elev=VIEW_ELEV, azim=azim)


    # ========== Sun moves along the arc ==========
    sun_x, sun_z = get_sun_position(t)
    sun_y = 0
    sun_pos = np.array([sun_x, sun_y, sun_z])


    # ========== Sun pulse oscillation (scaling) ==========
    pulse = SUN_PULSE_AMPLITUDE * np.sin(frame * SUN_PULSE_FREQ)
    sun_current_r = SUN_BASE_RADIUS + pulse


    scale_factor = sun_current_r / SUN_BASE_RADIUS
    S_sun = np.array([
        [scale_factor, 0,            0           ],
        [0,            scale_factor, 0           ],
        [0,            0,            scale_factor]
    ])


    sun_transformed = transform_points(S_sun, sun_pos, sun_points_unit)


    # ========== Solar panel sun-tracking rotation (about y axis) ==========
    pivot_center = np.array([0, 0, PIVOT_HEIGHT])


    sun_direction = sun_pos - pivot_center
    sun_direction_norm = sun_direction / np.linalg.norm(sun_direction)


    dir_xz = np.array([sun_direction_norm[0], 0.0, sun_direction_norm[2]])
    if np.linalg.norm(dir_xz) < 1e-6:
        dir_xz = np.array([0.0, 0.0, 1.0])
    dir_xz = dir_xz / np.linalg.norm(dir_xz)


    dx, dz = dir_xz[0], dir_xz[2]
    theta = np.arctan2(dx, dz)
    cos_t, sin_t = np.cos(theta), np.sin(theta)


    R_track = np.array([
        [cos_t, 0, sin_t],
        [0,     1, 0    ],
        [-sin_t,0, cos_t]
    ])


    panel_transformed = transform_points(R_track, pivot_center, panel_points_origin)


    # ========== Projection matrix P (parallel light, direction = sun -> scene) ==========
    # Light direction: from the sun toward the origin (unit vector)
    light_dir = -sun_direction_norm    # Light propagation direction (sun shines toward scene)


    P_shadow, T_shadow = make_projection_matrix(light_dir, floor_z=0.0)


    # Panel shadow = P_shadow @ panel + T_shadow
    panel_shadow_points = transform_points(P_shadow, T_shadow, panel_transformed)


    # ========== Two fixed stands ==========
    t_vals = np.linspace(0, 1, 20)


    stand_left_points = np.outer(1 - t_vals, STAND_BOTTOM_LEFT) + np.outer(t_vals, STAND_TOP_LEFT)
    stand_left_line.set_data(stand_left_points[:, 0], stand_left_points[:, 1])
    stand_left_line.set_3d_properties(stand_left_points[:, 2])


    stand_right_points = np.outer(1 - t_vals, STAND_BOTTOM_RIGHT) + np.outer(t_vals, STAND_TOP_RIGHT)
    stand_right_line.set_data(stand_right_points[:, 0], stand_right_points[:, 1])
    stand_right_line.set_3d_properties(stand_right_points[:, 2])


    # Stand shadow = P_shadow @ stand + T_shadow
    stand_left_shadow_points = transform_points(P_shadow, T_shadow, stand_left_points.T).T
    stand_left_shadow.set_data(stand_left_shadow_points[:, 0], stand_left_shadow_points[:, 1])
    stand_left_shadow.set_3d_properties(stand_left_shadow_points[:, 2])


    stand_right_shadow_points = transform_points(P_shadow, T_shadow, stand_right_points.T).T
    stand_right_shadow.set_data(stand_right_shadow_points[:, 0], stand_right_shadow_points[:, 1])
    stand_right_shadow.set_3d_properties(stand_right_shadow_points[:, 2])


    # ========== Update the view ==========
    sun._offsets3d = (sun_transformed[0], sun_transformed[1], sun_transformed[2])
    solar_panel._offsets3d = (panel_transformed[0], panel_transformed[1], panel_transformed[2])
    panel_shadow._offsets3d = (panel_shadow_points[0], panel_shadow_points[1], panel_shadow_points[2])


    # ========== Update left-side info ==========
    info_text.set_text(
        f"Sun-Tracking Solar Panel | Matrix Transformations\n"
        f"-----------------------------------------------------\n"
        f"Frame      = {frame} / {total_frames - 1}\n"
        f"t          = {t:.3f}\n"
        f"View azim  = {VIEW_AZIM_START + VIEW_AZIM_TOTAL_DEG * t:+.1f} deg\n"
        f"Sun pos    = ({sun_x:+.2f}, {sun_y:+.2f}, {sun_z:+.2f})\n"
        f"Sun radius = {sun_current_r:.3f}  (pulse = {pulse:+.3f})\n"
        f"Panel tilt = {np.degrees(theta):+7.2f} deg\n"
        f"cos(theta) = {cos_t:+.4f}\n"
        f"sin(theta) = {sin_t:+.4f}\n"
        f"Pivot      = ({pivot_center[0]:+.2f}, {pivot_center[1]:+.2f}, {pivot_center[2]:+.2f})"
    )


    # ========== Update right-side matrix data ==========
    if frame % MATRIX_UPDATE_INTERVAL == 0 or frame == total_frames - 1:
        sun_scale_mat = format_matrix(S_sun, "S_sun (uniform scale)")
        sun_trans_str = format_vector(sun_pos, "T_sun")


        panel_mat_str = format_matrix(R_track, "R_panel = R_y(theta)")


        shadow_mat_str = format_matrix(P_shadow, "P_shadow (projection)")






        matrix_text.set_text(
            f"TRANSFORMATION MATRICES\n"
            f"=========================================\n"
            f"General form:  x' = A @ x + T\n"
            f"\n"
            f"--- SUN (scale up and down + translate) ---\n"
            f"{sun_scale_mat}\n"
            f"{sun_trans_str}\n"
            f"\n"
            f"--- SOLAR PANEL (rotate about y-axis) ---\n"
            f"{panel_mat_str}\n"
            f"\n"
            f"--- SHADOW (projection to floor) ---\n"
            f"{shadow_mat_str}\n"
            f"\n"
        )


    return (sun, solar_panel, stand_left_line, stand_right_line,
            panel_shadow, stand_left_shadow, stand_right_shadow,
            info_text, matrix_text)




# ======================================================
# 10. Show preview window
# ======================================================
ani = FuncAnimation(
    fig, update, frames=total_frames, interval=PREVIEW_INTERVAL_MS, blit=False, repeat=True
)


plt.tight_layout()
plt.show()


# ======================================================
# 11. Save animation as mp4
# ======================================================
def ensure_ffmpeg():
    try:
        import imageio_ffmpeg
    except ImportError:
        print("Installing imageio-ffmpeg...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "imageio-ffmpeg"])
        imageio_ffmpeg = importlib.import_module("imageio_ffmpeg")
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    plt.rcParams["animation.ffmpeg_path"] = ffmpeg_path
    print("FFmpeg ready")




ensure_ffmpeg()
writer = FFMpegWriter(fps=OUTPUT_FPS, bitrate=5000)
import os
folder = os.path.dirname(os.path.abspath(__file__))
out_file = os.path.join(folder, "solar_tracking_pulseV2.mp4")


print("Saving animation...")
ani.save(out_file, writer=writer, dpi=140)
print(f"Animation saved: {out_file}")