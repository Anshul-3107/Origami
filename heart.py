import pygame
import numpy as np
import math
import random

pygame.init()

# ============================================================
#                    WINDOW CONFIGURATION
# ============================================================

WIDTH, HEIGHT = 1200, 850
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption(
    "CARDIAC — Anatomy of Life"
)

clock = pygame.time.Clock()

CX = WIDTH // 2
CY = 410

TAU = math.tau

sin = math.sin
cos = math.cos

BPM = 72

random.seed(42)

rng = random.Random(42)


# ============================================================
#                     VECTOR MATHEMATICS
# ============================================================

def normalize(v):

    return v / np.maximum(
        np.linalg.norm(
            v,
            axis=-1,
            keepdims=True
        ),
        1e-9
    )


def rotation(angle):

    return np.array([
        [cos(angle), sin(angle), 0],
        [-sin(angle), cos(angle), 0],
        [0, 0, 1]
    ])


def pulse(t, peak, width):

    return np.exp(
        -(
            ((t - peak + 0.5) % 1 - 0.5)
            / width
        ) ** 2
    )


def mix(a, b, t):

    t = max(0, min(1, t))

    return tuple(
        int(x + (y - x) * t)
        for x, y in zip(a, b)
    )


# ============================================================
#                     POINT CLOUD STORAGE
# ============================================================

cloud = []


def add_points(position, normal, kind, path):

    cloud.append(
        np.column_stack(
            (
                position,
                normal,
                np.full(len(position), kind),
                path
            )
        )
    )


# ============================================================
#                     HEART CHAMBERS
# ============================================================

# Format:
# Centre, radii, tilt, material type

chambers = [

    # Left ventricle
    (
        (0.25, -0.43, 0.00),
        (0.72, 1.18, 0.63),
        21,
        0
    ),

    # Right ventricle
    (
        (-0.35, -0.17, 0.27),
        (0.65, 0.94, 0.51),
        -18,
        0
    ),

    # Right atrium
    (
        (-0.64, 0.61, -0.04),
        (0.46, 0.53, 0.48),
        10,
        1
    ),

    # Left atrium
    (
        (0.48, 0.66, -0.23),
        (0.48, 0.48, 0.44),
        -10,
        1
    ),

    # Right atrial appendage
    (
        (-0.82, 0.76, 0.32),
        (0.25, 0.32, 0.24),
        20,
        1
    ),

    # Left atrial appendage
    (
        (0.68, 0.76, 0.25),
        (0.25, 0.28, 0.23),
        -25,
        1
    )
]


# ============================================================
#                 FIBONACCI SURFACE GENERATION
# ============================================================

for center, radii, angle, kind in chambers:

    count = int(
        10500 * radii[0] * radii[1]
    )

    i = np.arange(count)

    y = 1 - 2 * (i + 0.5) / count

    radius = np.sqrt(1 - y * y)

    theta = i * 2.39996323

    vectors = np.column_stack(
        (
            radius * np.cos(theta),
            y,
            radius * np.sin(theta)
        )
    )

    R = rotation(math.radians(angle))

    position = (vectors * radii) @ R + center

    normal = normalize(vectors / radii) @ R

    # Remove points hidden inside other chambers

    visible = np.ones(
        count,
        dtype=bool
    )

    for c, r, tilt, _ in chambers:

        local = (
            (position - c)
            @ rotation(math.radians(-tilt))
        ) / r

        visible &= (
            (local * local).sum(axis=1) > 0.995
        )

    add_points(
        position[visible],
        normal[visible],
        kind,
        (1 - y[visible]) / 2
    )


# ============================================================
#                  BLOOD VESSEL GENERATOR
# ============================================================

def vessel(kind, radius, a, b, c, d):

    t = np.linspace(
        0, 1, 65
    )[:, None]

    u = 1 - t

    # Cubic Bezier curve

    position = (
        u**3 * a
        + 3 * u * u * t * b
        + 3 * u * t * t * c
        + t**3 * d
    )

    tangent = normalize(
        np.gradient(position, axis=0)
    )

    left = normalize(
        np.cross(tangent, [0, 0, 1])
    )

    up = np.cross(
        tangent,
        left
    )

    ring_steps = max(
        7,
        int(145 * radius)
    )

    for angle in np.linspace(
        0,
        TAU,
        ring_steps,
        endpoint=False
    ):

        normal = (
            left * cos(angle)
            + up * sin(angle)
        )

        taper = 0.72 if kind == 4 else 0.14

        points = (
            position
            + normal
            * radius
            * (1 - t * taper)
        )

        add_points(
            points,
            normal,
            kind,
            t[:, 0]
        )


# ============================================================
#                         AORTA
# ============================================================

vessel(
    2,
    0.26,

    (0.10, 0.45, 0.00),
    (0.00, 1.98, 0.00),
    (1.17, 2.04, -0.20),
    (0.85, 0.61, -0.55)
)


# Aortic arch branches

for x, end, height in [

    (0.19, -0.29, 2.09),
    (0.45, 0.41, 2.20),
    (0.70, 1.13, 2.03)

]:

    vessel(
        2,
        0.11,

        (x, 1.48, -0.13),
        (x, 1.74, -0.14),
        (end, 1.90, -0.15),
        (end, height, -0.18)
    )


# ============================================================
#                     PULMONARY ARTERY
# ============================================================

vessel(
    3,
    0.22,

    (-0.23, 0.31, 0.42),
    (-0.26, 0.94, 0.58),
    (0.02, 1.45, 0.42),
    (0.25, 1.40, 0.12)
)


# ============================================================
#                       VENA CAVA
# ============================================================

# Superior vena cava

vessel(
    3,
    0.22,

    (-0.65, 0.65, -0.10),
    (-0.78, 1.00, -0.14),
    (-0.78, 1.55, -0.16),
    (-0.73, 1.88, -0.16)
)


# Inferior vena cava

vessel(
    3,
    0.18,

    (-0.60, 0.30, -0.20),
    (-0.70, 0.00, -0.40),
    (-0.65, -0.45, -0.48),
    (-0.60, -0.85, -0.50)
)


# ============================================================
#                  PULMONARY BLOOD VESSELS
# ============================================================

for side in [-1, 1]:

    vessel(
        3,
        0.16,

        (0.00, 1.30, 0.27),
        (0.40 * side, 1.50, 0.12),
        (0.80 * side, 1.35, -0.10),
        (1.16 * side, 1.20, -0.30)
    )

    for y in [0.43, 0.72]:

        vessel(
            2,
            0.12,

            (0.40 * side, y, -0.35),
            (0.62 * side, y, -0.50),
            (0.94 * side, y, -0.60),
            (1.18 * side, y + 0.12, -0.62)
        )


# ============================================================
#                   CORONARY BLOOD VESSELS
# ============================================================

vessel(
    4,
    0.045,

    (0.00, 0.64, 0.66),
    (-0.12, 0.10, 0.91),
    (0.12, -0.80, 0.72),
    (0.55, -1.45, 0.19)
)


vessel(
    4,
    0.032,

    (0.00, 0.31, 0.76),
    (-0.40, 0.20, 0.90),
    (-0.70, -0.16, 0.72),
    (-0.84, -0.48, 0.49)
)


vessel(
    4,
    0.032,

    (0.08, -0.35, 0.75),
    (0.42, -0.29, 0.69),
    (0.71, -0.55, 0.58),
    (0.86, -0.80, 0.31)
)


vessel(
    4,
    0.035,

    (0.00, 0.58, 0.64),
    (0.48, 0.63, 0.63),
    (0.92, 0.20, 0.35),
    (0.91, -0.31, 0.00)
)


# ============================================================
#                  FINAL HEART DATA
# ============================================================

data = np.vstack(cloud)

positions = data[:, :3]

normals = data[:, 3:6]

kinds = data[:, 6].astype(int)

paths = data[:, 7]

digits = np.random.default_rng(7).integers(
    0,
    2,
    len(data)
)


# ============================================================
#                     COLOUR PALETTE
# ============================================================

colors = [

    # Ventricles
    (255, 46, 87),

    # Atria
    (255, 98, 125),

    # Arteries
    (255, 60, 55),

    # Pulmonary vessels
    (48, 184, 255),

    # Coronary vessels
    (255, 180, 75)
]


# ============================================================
#                  BINARY GLYPH GENERATION
# ============================================================

glyphs = {}

for kind, color in enumerate(colors):

    for brightness in range(16):

        font = pygame.font.SysFont(
            "consolas",
            10 + brightness // 4,
            bold=True
        )

        rgb = [

            min(
                255,

                int(
                    channel
                    * (0.24 + brightness * 0.065)
                    + max(0, brightness - 11) * 29
                )
            )

            for channel in color
        ]

        for digit in range(2):

            glyphs[kind, brightness, digit] = (
                font.render(
                    str(digit),
                    True,
                    rgb
                ).convert_alpha()
            )


# ============================================================
#                       TYPOGRAPHY
# ============================================================

def create_text(text, size, color):

    font = pygame.font.SysFont(
        "consolas",
        size
    )

    return font.render(
        text,
        True,
        color
    )


def draw_centered(image, y):

    rect = image.get_rect(
        center=(CX, y)
    )

    screen.blit(image, rect)


title = create_text(
    "C A R D I A C",
    33,
    (244, 233, 237)
)

subtitle = create_text(
    "A N A T O M Y   O F   L I F E",
    13,
    (141, 160, 189)
)

footer = create_text(
    f"{BPM} BPM   /   SIMULATED ECG",
    16,
    (136, 186, 205)
)


# ============================================================
#                  CINEMATIC BACKGROUND
# ============================================================

background = pygame.Surface(
    (WIDTH, HEIGHT)
)

background.fill(
    (3, 6, 16)
)


# Radial atmospheric lighting

for radius in range(540, 0, -3):

    intensity = (
        1 - radius / 540
    ) ** 2

    color = (

        3 + int(36 * intensity),
        6 + int(5 * intensity),
        16 + int(22 * intensity)
    )

    pygame.draw.circle(
        background,
        color,
        (CX, CY),
        radius
    )


# ============================================================
#                   HOLOGRAPHIC RINGS
# ============================================================

for radius in [302, 310]:

    pygame.draw.circle(
        background,
        (29, 33, 54),
        (CX, CY),
        radius,
        1
    )


for i in range(120):

    angle = TAU * i / 120

    def mark(radius):

        return (
            CX + radius * cos(angle),
            CY + radius * sin(angle)
        )

    length = 320 if i % 5 == 0 else 314

    pygame.draw.aaline(
        background,
        (56, 62, 86),
        mark(310),
        mark(length)
    )


# ============================================================
#                    BACKGROUND PARTICLES
# ============================================================

stars = [

    (
        rng.randrange(WIDTH),
        rng.randrange(HEIGHT),
        rng.random() * TAU
    )

    for _ in range(320)
]


def draw_stars(time):

    for x, y, phase in stars:

        brightness = int(
            55 + 34 * sin(time + phase)
        )

        screen.set_at(
            (x, y),
            (
                brightness,
                brightness,
                brightness + 32
            )
        )


# ============================================================
#                    ORBITAL PARTICLES
# ============================================================

def draw_orbits(surface, time):

    for direction in [-1, 1]:

        for i in range(210):

            angle = (
                TAU * i / 210
                + direction * time * 0.25
            )

            x = (
                CX + 386 * cos(angle)
            )

            y = (
                CY
                + 81 * sin(angle)
                + direction * 102 * cos(angle)
            )

            brightness = int(

                42
                + 100
                * max(
                    0,
                    cos(angle - time * direction)
                ) ** 12
            )

            color = (

                brightness // 2,
                brightness,
                brightness + 35
            )

            pygame.draw.circle(
                surface,
                color,
                (int(x), int(y)),
                1
            )


# ============================================================
#                    CARDIAC MOVEMENT
# ============================================================

def calculate_heart(time, yaw):

    beat = time * BPM / 60

    # Ventricular contraction

    ventricular = pulse(
        beat,
        0.36,
        0.125
    )

    # Atrial contraction

    atrial = pulse(
        beat,
        0.12,
        0.078
    )

    p = positions.copy()

    contraction = np.choose(

        kinds,

        [
            ventricular,
            atrial,
            0,
            0,
            ventricular
        ]
    )

    # Width contraction

    p[:, 0] *= (
        1 - 0.095 * contraction
    )

    # Depth contraction

    p[:, 2] *= (
        1 - 0.075 * contraction
    )

    # Longitudinal contraction

    p[:, 1] += (

        0.09
        * contraction
        * (0.5 - p[:, 1])
    )

    # Travelling pressure wave

    wave = pulse(
        beat - paths * 0.31,
        0.39,
        0.095
    )

    expansion = (

        0.014
        * wave
        * (kinds >= 2)
    )

    p += normals * expansion[:, None]

    # Gentle automatic rotation

    angle = yaw + 0.42 * sin(0.58 * time)

    R = np.array([

        [cos(angle), 0, -sin(angle)],
        [0, 1, 0],
        [sin(angle), 0, cos(angle)]
    ])

    p = p @ R

    n = normals @ R

    # Perspective projection

    scale = 147 / (
        1 - p[:, 2] * 0.095
    )

    X = (
        CX + p[:, 0] * scale
    )

    Y = (

        458
        - p[:, 1] * scale
        + 3 * sin(time)
    )

    # Directional lighting

    light = n @ np.array(
        [-0.49, 0.56, 0.66]
    )

    # Diffuse lighting and rim lighting

    brightness = (

        3
        + 7 * np.maximum(light, 0)
        + 5 * (1 - n[:, 2]) ** 3
        + 2 * ventricular
    )

    # Pulse illumination

    brightness += (

        wave
        * np.where(kinds >= 2, 7, 2)
        + (kinds == 4) * 4
    )

    brightness = np.clip(
        brightness,
        0,
        15
    ).astype(int)

    # Back-face removal

    visible = np.flatnonzero(
        n[:, 2] > -0.03
    )

    # Retain the nearest digit in each screen cell

    cells = (

        (Y[visible] // 8) * 300
        + X[visible] // 6
    )

    order = np.lexsort(
        (
            -p[visible, 2],
            cells
        )
    )

    unique = np.r_[

        True,

        np.diff(cells[order]) != 0
    ]

    visible = visible[
        order[unique]
    ]

    return X, Y, brightness, visible


# ============================================================
#                     DRAW BINARY HEART
# ============================================================

def draw_heart(surface, time, yaw):

    X, Y, brightness, visible = calculate_heart(
        time,
        yaw
    )

    sprites = [

        (

            glyphs[
                kinds[i],
                brightness[i],
                digits[i]
            ],

            (
                int(X[i]) - 3,
                int(Y[i]) - 6
            )
        )

        for i in visible
    ]

    surface.blits(
        sprites,
        False
    )


# ============================================================
#                      ECG ANIMATION
# ============================================================

def draw_ecg(surface, time):

    beat = time * BPM / 60

    x = np.arange(230, 971)

    phase = (

        beat
        - (970 - x) / 185
    )

    # P wave

    p_wave = 6 * pulse(
        phase, 0.10, 0.040
    )

    # Q wave

    q_wave = -8 * pulse(
        phase, 0.216, 0.017
    )

    # R wave

    r_wave = 39 * pulse(
        phase, 0.250, 0.014
    )

    # S wave

    s_wave = -15 * pulse(
        phase, 0.282, 0.021
    )

    # T wave

    t_wave = 10 * pulse(
        phase, 0.540, 0.070
    )

    ecg = (

        p_wave
        + q_wave
        + r_wave
        + s_wave
        + t_wave
    )

    points = list(
        zip(
            x.tolist(),
            (764 - ecg).tolist()
        )
    )

    pygame.draw.aalines(
        surface,
        (70, 219, 228),
        False,
        points
    )

    # Leading illuminated point

    pygame.draw.circle(
        surface,
        (215, 255, 255),
        (
            970,
            int(764 - ecg[-1])
        ),
        3
    )


# ============================================================
#                      NEON BLOOM
# ============================================================

def apply_bloom(surface):

    for factor in [5, 16]:

        small = pygame.transform.smoothscale(

            surface,

            (
                WIDTH // factor,
                HEIGHT // factor
            )
        )

        glow = pygame.transform.smoothscale(

            small,

            (
                WIDTH,
                HEIGHT
            )
        )

        screen.blit(

            glow,
            (0, 0),

            special_flags=pygame.BLEND_ADD
        )


# ============================================================
#                    RENDERING SYSTEM
# ============================================================

layer = pygame.Surface(
    (WIDTH, HEIGHT)
)


def render(time, yaw, show_orbits):

    # Background

    screen.blit(
        background,
        (0, 0)
    )

    draw_stars(time)

    # Clear luminous layer

    layer.fill((0, 0, 0))

    # Orbital particles

    if show_orbits:

        draw_orbits(
            layer,
            time
        )

    # Anatomical heart

    draw_heart(
        layer,
        time,
        yaw
    )

    # ECG waveform

    draw_ecg(
        layer,
        time
    )

    # Neon lighting

    apply_bloom(layer)

    screen.blit(

        layer,
        (0, 0),

        special_flags=pygame.BLEND_ADD
    )

    # Typography

    draw_centered(
        title,
        43
    )

    draw_centered(
        subtitle,
        76
    )

    draw_centered(
        footer,
        810
    )

    pygame.display.flip()


# ============================================================
#                      MAIN ANIMATION
# ============================================================

running = True
paused = False
fullscreen = False
show_orbits = True

time = 0.0
yaw = 0.0


while running:

    dt = clock.tick(FPS) / 1000

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        elif event.type == pygame.KEYDOWN:

            # Exit

            if event.key == pygame.K_ESCAPE:

                running = False

            # Pause animation

            elif event.key == pygame.K_SPACE:

                paused = not paused

            # Restart

            elif event.key == pygame.K_r:

                time = 0.0
                yaw = 0.0

            # Toggle orbital particles

            elif event.key == pygame.K_o:

                show_orbits = not show_orbits

            # Screenshot

            elif event.key == pygame.K_s:

                pygame.image.save(
                    screen,
                    "cardiac.png"
                )

                print("Screenshot saved!")

            # Fullscreen

            elif event.key == pygame.K_f:

                fullscreen = not fullscreen

                flags = (

                    pygame.FULLSCREEN | pygame.SCALED

                    if fullscreen else 0
                )

                screen = pygame.display.set_mode(
                    (WIDTH, HEIGHT),
                    flags
                )

    # Manual 3D rotation

    keys = pygame.key.get_pressed()

    yaw += (

        keys[pygame.K_RIGHT]
        - keys[pygame.K_LEFT]

    ) * dt * 1.5

    # Update animation

    if not paused:

        time += dt

    render(
        time,
        yaw,
        show_orbits
    )


pygame.quit()