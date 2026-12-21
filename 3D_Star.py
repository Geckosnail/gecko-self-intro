# Jeremy  20/9/2026 ^^
import numpy as np  # py -m pip install numpy    (if you don't have numpy, copy that command)
import time   # Python's default function. For time.sleep()
import shutil # Used to obtain your terminal size



SCREEN_SIZE = 35  # Idk how big is your screen. I hope 35 is fine
STAR_POINTS = 5          # 5-pointed star
OUTER_RADIUS = 1.0
INNER_RADIUS = 0.45      # closer to outer = sharper points
THICKNESS = 0.2         

# Text shown below the star  
TEXT = "Thank you for your drawing :3"
TEXT1 = "It is soooo beuuuuuutiiiifulllll !!!"   
TEXT2 = "I Love it !!!!!"
#  HEHE I really like your drawing

ILLUMINATION = np.array(list(".,-~:;=!*#$@"))  # Different characters that represent different light level

A = 0.0  # Starting positions
B = 0.0

K2 = 6
K1 = SCREEN_SIZE * K2 * 3 / 8

ROTATION_SPEED_X = 0.06    # Speed of rotations along x or z axis
ROTATION_SPEED_Z = 0.02    # You can try setting one of the number to zero and see what happens :D

FRAME_DELAY = 0.025      # Fps. Increase this number if too laggy

SHADE_FRONT = 0.25   
SHADE_BACK  = 0.55 
SHADE_SIDE  = 0.85  

def star_vertices(points=STAR_POINTS, outer=OUTER_RADIUS, inner=INNER_RADIUS):
    
    n = points * 2
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False) - np.pi / 2
    radii = np.empty(n)
    radii[0::2] = outer
    radii[1::2] = inner
    x = radii * np.cos(angles)
    y = radii * np.sin(angles)
    return x, y


def star_edges(points=STAR_POINTS, outer=OUTER_RADIUS, inner=INNER_RADIUS, samples_per_edge=30):
    
    vx, vy = star_vertices(points, outer, inner)
    n = len(vx)
    xs, ys = [], []
    for i in range(n):
        j = (i + 1) % n
        t = np.linspace(0, 1, samples_per_edge, endpoint=False)
        xs.append(vx[i] + (vx[j] - vx[i]) * t)
        ys.append(vy[i] + (vy[j] - vy[i]) * t)
    return np.concatenate(xs), np.concatenate(ys)


def star_fill_points(points=STAR_POINTS, outer=OUTER_RADIUS, inner=INNER_RADIUS, grid=50):
    
    vx, vy = star_vertices(points, outer, inner)
    n = len(vx)

    xs = np.linspace(-outer, outer, grid)
    ys = np.linspace(-outer, outer, grid)
    X, Y = np.meshgrid(xs, ys)

    inside = np.zeros_like(X, dtype=bool)

    for i in range(n):
        j = (i + 1) % n
        ax, ay = 0.0, 0.0
        bx, by = vx[i], vy[i]
        cx, cy = vx[j], vy[j]

        v0x, v0y = bx - ax, by - ay
        v1x, v1y = cx - ax, cy - ay
        v2x, v2y = X - ax, Y - ay

        den = v0x * v1y - v1x * v0y
        den = np.where(den == 0, 1e-9, den)

        u = (v2x * v1y - v1x * v2y) / den
        v = (v0x * v2y - v2x * v0y) / den

        inside |= (u >= 0) & (v >= 0) & (u + v <= 1)

    return X[inside], Y[inside]

def build_front_face():
    
    xs, ys = star_fill_points(grid=55)
    zs = np.full_like(xs, THICKNESS / 2)
    return xs, ys, zs

def build_back_face():
  
    xs, ys = star_fill_points(grid=55)
    zs = np.full_like(xs, -THICKNESS / 2)
    return xs, ys, zs

def build_side_walls():
    
    xs_edge, ys_edge = star_edges(samples_per_edge=20)
    n = len(xs_edge)

    depth_samples = 8
    ts = np.linspace(-THICKNESS / 2, THICKNESS / 2, depth_samples)

    all_x, all_y, all_z = [], [], []

    for i in range(n):
        for t in ts:
            all_x.append(xs_edge[i])
            all_y.append(ys_edge[i])
            all_z.append(t)

    return np.array(all_x), np.array(all_y), np.array(all_z)

def render_frame(A, B):
    cosA = np.cos(A)
    sinA = np.sin(A)
    cosB = np.cos(B)
    sinB = np.sin(B)

    output = np.full((SCREEN_SIZE, SCREEN_SIZE), " ")
    zbuffer = np.zeros((SCREEN_SIZE, SCREEN_SIZE))

    fx, fy, fz = build_front_face()
    bx, by, bz = build_back_face()
    sx, sy, sz = build_side_walls()

    xs = np.concatenate([fx, bx, sx])
    ys = np.concatenate([fy, by, sy])
    zs = np.concatenate([fz, bz, sz])

    shades = np.concatenate([
        np.full_like(fx, SHADE_FRONT),
        np.full_like(bx, SHADE_BACK),
        np.full_like(sx, SHADE_SIDE),
    ])

    pts = np.stack([xs, ys, zs], axis=-1)

    y1 = pts[..., 1] * cosA - pts[..., 2] * sinA
    z1 = pts[..., 1] * sinA + pts[..., 2] * cosA
    x1 = pts[..., 0]

    x2 = x1 * cosB - y1 * sinB
    y2 = x1 * sinB + y1 * cosB
    z2 = z1

    z2 += K2
    ooz = 1 / z2

    xp = (SCREEN_SIZE / 2 + K1 * ooz * x2).astype(int)
    yp = (SCREEN_SIZE / 2 - K1 * ooz * y2).astype(int)

    chars = ILLUMINATION[
        (shades * (len(ILLUMINATION) - 1)).astype(int)
    ]

    xp = xp.ravel()
    yp = yp.ravel()
    ooz = ooz.ravel()
    chars = chars.ravel()

    for xpix, ypix, depth, char in zip(xp, yp, ooz, chars):
        if 0 <= xpix < SCREEN_SIZE and 0 <= ypix < SCREEN_SIZE:
            if depth > zbuffer[ypix, xpix]:
                zbuffer[ypix, xpix] = depth
                output[ypix, xpix] = char

    return output


def print_centered(frame):
    frame_lines = ["".join(row) for row in frame]

    for _ in range(3):
        if frame_lines and not frame_lines[-1].strip():
            frame_lines.pop()
        else:
            break

    terminal_width, terminal_height = shutil.get_terminal_size(fallback=(80, 24))

    total_height = len(frame_lines) + 1
    vertical_pad = max(0, (terminal_height - total_height) // 2)
    horizontal_pad = max(0, (terminal_width - SCREEN_SIZE) // 2)

    print("\n" * vertical_pad, end="")

    prefix = " " * horizontal_pad
    for line in frame_lines:
        print(prefix + line)

    text_pad = max(0, (terminal_width - len(TEXT)) // 2)
    print(" " * text_pad + TEXT)
    print(" " * text_pad + TEXT1 + TEXT2)



def main():
    global A, B

    while True:  # Looooooop  infinitely   (Press Ctrl + C in the terminal if you want to stop it)
        A += ROTATION_SPEED_X            # Starting Pos + Speed => New Pos
        B += ROTATION_SPEED_Z

        frame = render_frame(A, B)     # Render the next frame with new positions

        print("\033[2J\033[H", end="")
        print_centered(frame)
        time.sleep(FRAME_DELAY)      # wait 1 fps


if __name__ == "__main__":
    main()


# Hi K.
# I hope you like this spinning star  o w o
# This thing is actually related with the matrix transform thing we learnt in INTC modeling the world
# (But I still do not totally understand it. I only understand 60% of the code, the rest and generated by AI or research in Google.)
