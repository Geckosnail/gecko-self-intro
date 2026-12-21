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

# ------------------------------------------------------------
# 1. Create a cube as a collection of dots
# ------------------------------------------------------------

def create_cube_dots(n=10):
    """
    Create points on the surface of a cube [-1,1] x [-1,1] x [-1,1].
    Returns a 3 x N array, where each column is a point [x, y, z]^T.
    """
    values = np.linspace(-1, 1, n)
    points = []

    # Six faces of the cube
    for x in [-1, 1]:
        for y in values:
            for z in values:
                points.append([x, y, z])

    for y in [-1, 1]:
        for x in values:
            for z in values:
                points.append([x, y, z])

    for z in [-1, 1]:
        for x in values:
            for y in values:
                points.append([x, y, z])

    points = np.array(points).T   # Shape becomes 3 x N
    return points

def create_sphere_dots(n_theta=30, n_phi=15, radius=1):
    points = []

    theta_values = np.linspace(0, 2*np.pi, n_theta)
    phi_values = np.linspace(0, np.pi, n_phi)

    for theta in theta_values:
        for phi in phi_values:
            x = radius * np.sin(phi) * np.cos(theta)
            y = radius * np.sin(phi) * np.sin(theta)
            z = radius * np.cos(phi)
            points.append([x, y, z])

    return np.array(points).T

points = create_cube_dots(12)

# ------------------------------------------------------------
# 2. Define 3D transformation matrices
# ------------------------------------------------------------

def rotation_z(theta):
    """
    Rotation about the z-axis.
    """
    return np.array([
        [np.cos(theta), -np.sin(theta), 0],
        [np.sin(theta),  np.cos(theta), 0],
        [0,              0,             1]
    ])

def scaling(sx, sy, sz):
    """
    Scaling in the x, y, and z directions.
    """
    return np.array([
        [sx, 0,  0],
        [0,  sy, 0],
        [0,  0,  sz]
    ])

def shear_xz(k):
    """
    Shear in the x-direction depending on z.

    x' = x + k z
    y' = y
    z' = z
    """
    return np.array([
        [1, 0, k],
        [0, 1, 0],
        [0, 0, 1]
    ])

def transform_points(A, b):
    """
    Apply x' = A x + b to all points.
    """
    return A @ points + b.reshape(3, 1)

# ------------------------------------------------------------
# 3. Final transformation values
# ------------------------------------------------------------

R_final = rotation_z(np.deg2rad(60))
S_final = scaling(1.4, 0.7, 1.2)
H_final = shear_xz(0.8)

b_final = np.array([1.2, -0.6, 1.0])

# Final transformation:
#
# x' = A x + b
#
# where
#
# A = H S R
#
# This means:
# 1. Rotate first
# 2. Scale second
# 3. Shear third
# 4. Translate last

# ------------------------------------------------------------
# 4. Set up the figure
# ------------------------------------------------------------

fig = plt.figure(figsize=(9, 7))
ax = fig.add_subplot(111, projection="3d")

# Original cube dots, shown in light gray
original = points
ax.scatter(
    original[0], original[1], original[2],
    color="lightgray",
    s=10,
    alpha=0.25,
    label="Original cube"
)

# Animated transformed cube dots
animated_points = transform_points(np.eye(3), np.array([0, 0, 0]))

dots = ax.scatter(
    animated_points[0],
    animated_points[1],
    animated_points[2],
    color="cornflowerblue",
    s=18,
    alpha=0.85,
    label="Transformed cube"
)

# Coordinate axes
ax.plot([-4, 4], [0, 0], [0, 0], color="red", linewidth=1)
ax.plot([0, 0], [-4, 4], [0, 0], color="green", linewidth=1)
ax.plot([0, 0], [0, 0], [-4, 4], color="blue", linewidth=1)

ax.text(4.2, 0, 0, "x", color="red")
ax.text(0, 4.2, 0, "y", color="green")
ax.text(0, 0, 4.2, "z", color="blue")

ax.set_xlim(-4, 4)
ax.set_ylim(-4, 4)
ax.set_zlim(-4, 4)

ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_zlabel("z")

ax.set_box_aspect([1, 1, 1])
ax.view_init(elev=25, azim=35)

info_text = ax.text2D(
    0.02, 0.95,
    "",
    transform=ax.transAxes,
    fontsize=10,
    verticalalignment="top",
    family="monospace"
)

# ------------------------------------------------------------
# 5. Animation settings
# ------------------------------------------------------------

frames_per_stage = 50
number_of_stages = 4
total_frames = frames_per_stage * number_of_stages

def smoothstep(t):
    """
    Smooth interpolation from 0 to 1.
    """
    return t * t * (3 - 2 * t)

# ------------------------------------------------------------
# 6. Update function for animation
# ------------------------------------------------------------

def update(frame):
    stage = frame // frames_per_stage
    local_frame = frame % frames_per_stage

    t = local_frame / (frames_per_stage - 1)
    t = smoothstep(t)

    if stage == 0:
        # Stage 1: Rotation about z-axis
        theta = t * np.deg2rad(60)

        A = rotation_z(theta)
        b = np.array([0, 0, 0])

        stage_name = "Stage 1: Rotation about z-axis"
        description = f"theta = {np.rad2deg(theta):.1f} degrees"

    elif stage == 1:
        # Stage 2: Scaling after rotation
        sx = 1 + t * (1.4 - 1)
        sy = 1 + t * (0.7 - 1)
        sz = 1 + t * (1.2 - 1)

        S = scaling(sx, sy, sz)

        A = S @ R_final
        b = np.array([0, 0, 0])

        stage_name = "Stage 2: Scaling after rotation"
        description = f"sx = {sx:.2f}, sy = {sy:.2f}, sz = {sz:.2f}"

    elif stage == 2:
        # Stage 3: Shear after rotation and scaling
        k = t * 0.8

        H = shear_xz(k)

        A = H @ S_final @ R_final
        b = np.array([0, 0, 0])

        stage_name = "Stage 3: Shear after scaling"
        description = f"x' = x + {k:.2f}z"

    else:
        # Stage 4: Translation
        A = H_final @ S_final @ R_final
        b = t * b_final

        stage_name = "Stage 4: Translation"
        description = f"b = ({b[0]:.2f}, {b[1]:.2f}, {b[2]:.2f})"

    # Transform points
    new_points = transform_points(A, b)

    # Update scatter plot
    dots._offsets3d = (
        new_points[0],
        new_points[1],
        new_points[2]
    )

    # Display matrix and vector
    matrix_string = np.array2string(
        A,
        precision=2,
        suppress_small=True
    )

    vector_string = np.array2string(
        b,
        precision=2,
        suppress_small=True
    )

    info_text.set_text(
        f"{stage_name}\n"
        f"{description}\n\n"
        f"Current matrix A:\n{matrix_string}\n\n"
        f"Translation vector b:\n{vector_string}\n\n"
        f"Point rule:\n"
        f"x' = A x + b"
    )

    return dots, info_text

# ------------------------------------------------------------
# 7. Create animation
# ------------------------------------------------------------

ani = FuncAnimation(
    fig,
    update,
    frames=total_frames,
    interval=40,
    blit=False,
    repeat=True
)


# Install/use FFmpeg and save animation
import importlib
from matplotlib.animation import FFMpegWriter

def ensure_ffmpeg():
    try:
        import imageio_ffmpeg
    except ImportError:
        print("Installing imageio-ffmpeg...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "imageio-ffmpeg"
        ])
        imageio_ffmpeg = importlib.import_module("imageio_ffmpeg")

    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    plt.rcParams["animation.ffmpeg_path"] = ffmpeg_path
    print("FFmpeg path:", ffmpeg_path)

ensure_ffmpeg()

writer = FFMpegWriter(fps=25, bitrate=1800)

import os
folder = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(folder, "3d_matrix_animation.mp4")

ani.save(output_path, writer=writer, dpi=150)

print("Saved to:", output_path)

plt.tight_layout()
plt.show()