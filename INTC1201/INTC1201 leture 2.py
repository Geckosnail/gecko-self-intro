# Import some nice pre-existing coding packages for our quick use
# and give them some short names for our convenience
import numpy as np
import plotly.graph_objects as go

# Define a function for making a 3D cylinder centred at (0,0,0) along the z-axis
def generate_cylinder_coords(radius, height, num_theta=50, num_height=20):
    theta = np.linspace(0, 2 * np.pi, num_theta)
    z = np.linspace(0, height, num_height)
    theta, z = np.meshgrid(theta, z)

    x = radius * np.cos(theta)
    y = radius * np.sin(theta)

    return x, y, z

def apply_transformation(x, y, z, transformation_matrix):
    # Apply the transformation
    coords_matrix = np.vstack((x.flatten(), y.flatten(), z.flatten())).T
    transformed_coords = np.dot(coords_matrix, transformation_matrix.T)

    # Convert back to Cartesian coordinates
    transformed_x = transformed_coords[:, 0].reshape(x.shape)
    transformed_y = transformed_coords[:, 1].reshape(y.shape)
    transformed_z = transformed_coords[:, 2].reshape(z.shape)

    return transformed_x, transformed_y, transformed_z

radius = 1
height = 3
x_orig, y_orig, z_orig = generate_cylinder_coords(radius, height)


fig = go.Figure(data=[go.Surface(x=x_orig, y=y_orig, z=z_orig)])
fig.update_layout(title='Original 3D Cylinder', autosize=False,
                  width=700, height=700,
                  margin=dict(l=65, r=50, b=65, t=65))
fig.show()



def drawTransfermedCylinder(trans_matrix,title):
    

    # trans_matrix = np.array([
    #     [1, 0, 1],
    #     [0, 1, 0],
    #     [-1, 0, 1]
    # ])

    x_transformed, y_transformed, z_transformed = apply_transformation(x_orig, y_orig, z_orig, trans_matrix)

    fig = go.Figure(data=[go.Surface(x=x_transformed, y=y_transformed, z=z_transformed)])
    fig.update_layout(title=title, autosize=False,
                    width=700, height=700,
                    margin=dict(l=65, r=50, b=65, t=90))
    fig.show()


trans_matrix = np.array([
        [0.707, 0, 0.707],
        [0, 1, 0],
        [-0.707, 0, 0.707]
    ])
drawTransfermedCylinder(trans_matrix, """ [0.707, 0, 0.707],
        [0, 1, 0],
        [-0.707, 0, 0.707]""")

trans_matrix = np.array([
        [1, 0, 0],
        [0, 1, 0],
        [0, 0, -1]
    ])
drawTransfermedCylinder(trans_matrix, """[1, 0, 0],
        [0, 1, 0],
        [0, 0, -1]""")

trans_matrix = np.array([
        [1, 0, 0],
        [0, 1, 0],
        [0, 0, 1]
    ])
drawTransfermedCylinder(trans_matrix, """[1, 0, 0],
        [0, 1, 0],
        [0, 0, 1]""")

trans_matrix = np.array([
        [1, 0, 1],
        [0, 1, 1],
        [0, 0, 1]
    ])
drawTransfermedCylinder(trans_matrix, """[1, 0, 1],
        [0, 1, 1],
        [0, 0, 1]""")

trans_matrix = np.array([
        [2, 0, 0],
        [0, 1, 0],
        [0, 0, 1]
    ])
drawTransfermedCylinder(trans_matrix, """[2, 0, 0],
        [0, 1, 0],
        [0, 0, 1]""")