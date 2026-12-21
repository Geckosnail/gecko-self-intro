import numpy as np
import matplotlib.pyplot as plt

# Generate the circle's points
radius = 1.0
num_points = 100
theta = np.linspace(0, 2 * np.pi, num_points)
circle_x = radius * np.cos(theta)
circle_y = radius * np.sin(theta)

# Combine x and y coordinates into a 2xN array (homogeneous coordinates for easier transformations)
# Add a row of ones for translation in 2D affine transformations
circle_points = np.array([circle_x, circle_y, np.ones(num_points)])

plt.figure(figsize=(8, 6))
plt.plot(circle_x, circle_y, label='Original Circle', linestyle='--')
#plt.plot(transformed_x, transformed_y, label='Transformed Circle')
plt.xlabel('X-axis')
plt.ylabel('Y-axis')
#plt.title('Circle Transformation using Matrix')
plt.axvline(0, color='gray', linewidth=0.5)
plt.axhline(0, color='gray', linewidth=0.5)
plt.grid(True, linestyle=':', alpha=0.7)
plt.legend()
plt.axis('equal') # Ensure equal scaling on both axes for true circle representation
plt.show()

transformation_matrix = np.array([
    [1, 2, 0],
    [3, 4, 0],
    [0, 0, 1]
])

# 3. Apply the transformation
transformed_circle_points = np.dot(transformation_matrix, circle_points)

# Extract transformed x and y coordinates
transformed_x = transformed_circle_points[0, :]
transformed_y = transformed_circle_points[1, :]

plt.figure(figsize=(8, 6))
plt.plot(circle_x, circle_y, label='Original Circle', linestyle='--')
plt.plot(transformed_x, transformed_y, label='Transformed Circle')
plt.xlabel('X-axis')
plt.ylabel('Y-axis')
plt.title('Circle Transformation using Matrix')
plt.axvline(0, color='gray', linewidth=0.5)
plt.axhline(0, color='gray', linewidth=0.5)
plt.grid(True, linestyle=':', alpha=0.7)
plt.legend()
plt.axis('equal') # Ensure equal scaling on both axes for true circle representation
plt.show()

