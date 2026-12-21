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

# ------------------------------------------------------------
# Point-generating functions
# ------------------------------------------------------------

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


def create_helix_dots(n=300, radius=1, height=3, turns=3):
    t = np.linspace(0, 2*np.pi*turns, n)

    x = radius * np.cos(t)
    y = radius * np.sin(t)
    z = np.linspace(-height/2, height/2, n)

    return np.vstack([x, y, z])

def create_letter_L_dots(n=15):
    points = []

    # Vertical bar of L
    for z in np.linspace(-1, 1, n):
        for x in np.linspace(-0.2, 0.2, 4):
            for y in np.linspace(-0.2, 0.2, 4):
                points.append([x, y, z])

    # Bottom bar of L
    for x in np.linspace(0, 1.2, n):
        for y in np.linspace(-0.2, 0.2, 4):
            for z in np.linspace(-1, -0.7, 4):
                points.append([x, y, z])

    return np.array(points).T

def create_pyramid_dots(n=20):
    points = []

    # Base square z = -1
    values = np.linspace(-1, 1, n)
    for x in values:
        for y in values:
            points.append([x, y, -1])

    # Four triangular sides
    apex = np.array([0, 0, 1])

    base_edges = [
        (np.array([-1, -1, -1]), np.array([1, -1, -1])),
        (np.array([1, -1, -1]), np.array([1, 1, -1])),
        (np.array([1, 1, -1]), np.array([-1, 1, -1])),
        (np.array([-1, 1, -1]), np.array([-1, -1, -1]))
    ]

    for p1, p2 in base_edges:
        for s in np.linspace(0, 1, n):
            edge_point = (1-s)*p1 + s*p2
            for t in np.linspace(0, 1, n):
                point = (1-t)*edge_point + t*apex
                points.append(point)

    return np.array(points).T

def create_torus_dots(n_u=40, n_v=20, R=1.2, r=0.35):
    points = []

    u_values = np.linspace(0, 2*np.pi, n_u)
    v_values = np.linspace(0, 2*np.pi, n_v)

    for u in u_values:
        for v in v_values:
            x = (R + r*np.cos(v)) * np.cos(u)
            y = (R + r*np.cos(v)) * np.sin(u)
            z = r * np.sin(v)
            points.append([x, y, z])

    return np.array(points).T

def create_star_dots(n=200):
    points = []

    for i in range(12):
        angle = i * 2*np.pi / 12
        direction = np.array([np.cos(angle), np.sin(angle), 0])

        for r in np.linspace(0, 1.5, n // 12):
            x, y, z = r * direction
            points.append([x, y, z])

    # Add a vertical line through the center
    for z in np.linspace(-1, 1, 50):
        points.append([0, 0, z])

    return np.array(points).T

# ------------------------------------------------------------
# Plotting helper
# ------------------------------------------------------------

def plot_point_set(ax, points, color="blue", size=20, label=None, alpha=0.8):
    """
    Plot a set of 3D points.

    points should have shape 3 x N.
    """
    ax.scatter(
        points[0],
        points[1],
        points[2],
        color=color,
        s=size,
        alpha=alpha,
        label=label
    )

# ------------------------------------------------------------
# Create point sets
# ------------------------------------------------------------

shape1 = create_sphere_dots(n_theta=20, n_phi=25, radius=2)
shape2 = create_helix_dots()
shape3 = create_torus_dots(n_u=30, n_v=25, R=1.3, r=0.4)

# Move the shapes so they do not overlap
shape1 = shape1 + np.array([[-3], [0], [0]])
shape2 = shape2 + np.array([[0], [0], [0]])
shape3 = shape3 + np.array([[3], [0], [0]])

# ------------------------------------------------------------
# Plot
# ------------------------------------------------------------

fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection="3d")

plot_point_set(ax, shape1, color="blue", size=10, label="Sphere", alpha=0.6)
plot_point_set(ax, shape2, color="red", size=15, label="Helix", alpha=0.9)
plot_point_set(ax, shape3, color="green", size=10, label="Torus", alpha=0.6)

# Draw coordinate axes
ax.plot([-5, 5], [0, 0], [0, 0], color="red", linewidth=1)
ax.plot([0, 0], [-3, 3], [0, 0], color="green", linewidth=1)
ax.plot([0, 0], [0, 0], [-3, 3], color="blue", linewidth=1)

ax.text(5.2, 0, 0, "x", color="red")
ax.text(0, 3.2, 0, "y", color="green")
ax.text(0, 0, 3.2, "z", color="blue")

ax.set_xlabel("x")
ax.set_ylabel("y")
ax.set_zlabel("z")

ax.set_xlim(-5, 5)
ax.set_ylim(-3, 3)
ax.set_zlim(-3, 3)

ax.set_box_aspect([10, 6, 6])
ax.legend()

plt.show()