import pygame
import turtle
import math
import random

pygame.init()

WIDTH, HEIGHT = 1200, 850
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CARDIAC — Anatomy of Life")

clock = pygame.time.Clock()
Vector = turtle.Vec2D
TAU = math.tau

CX, CY = WIDTH // 2, HEIGHT // 2 + 25

random.seed(42)

# -------------------- Binary Glyphs --------------------

glyphs = {}

for size in range(8, 19):
    font = pygame.font.SysFont("consolas", size)

    for brightness in range(15, 256, 15):
        for digit in ("0", "1"):
            glyphs[digit, size, brightness] = font.render(
                digit, True, (brightness,) * 3
            )


def draw_digit(digit, x, y, size, brightness):
    size = max(8, min(18, int(size)))
    brightness = max(
        15, min(255, int(brightness / 15) * 15)
    )

    image = glyphs[digit, size, brightness]

    screen.blit(
        image,
        (
            int(x - image.get_width() / 2),
            int(y - image.get_height() / 2)
        )
    )


# -------------------- Vector Mathematics --------------------

def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def multiply(v, s):
    return tuple(x * s for x in v)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0]
    )


def normalize(v):
    length = math.sqrt(sum(x * x for x in v))
    return tuple(x / max(length, 0.0001) for x in v)


def get_rot_trig(ax, ay, az):
    return (
        math.cos(ax), math.sin(ax),
        math.cos(ay), math.sin(ay),
        math.cos(az), math.sin(az)
    )


def rotate_fast(x, y, z, trig):
    cx, sx, cy, sy, cz, sz = trig

    y1 = y * cx - z * sx
    z1 = y * sx + z * cx

    z2 = z1 * cy - x * sy
    x2 = z1 * sy + x * cy

    x3 = x2 * cz - y1 * sz
    y3 = x2 * sz + y1 * cz

    return x3, y3, z2


# -------------------- Anatomical Geometry --------------------

heart_points = []
chambers = []


def add_point(position, normal, part, shade=1):
    heart_points.append((
        position,
        normalize(normal),
        random.choice(("0", "1")),
        random.uniform(0, TAU),
        part,
        shade
    ))


def ellipsoid(center, radii, count, part, tilt=0):
    chambers.append((center, radii, tilt, part))

    for i in range(count):

        y = 1 - 2 * (i + 0.5) / count
        radius = math.sqrt(1 - y * y)
        theta = i * 2.399963

        ux = radius * math.cos(theta)
        uy = y
        uz = radius * math.sin(theta)

        x = ux * radii[0]
        y = uy * radii[1]
        z = uz * radii[2]

        # Irregular organic surface
        deformation = (
            1
            + 0.025 * math.sin(theta * 3)
            * math.cos(uy * 7)
        )

        x *= deformation
        y *= deformation
        z *= deformation

        x, y = Vector(x, y).rotate(tilt)

        position = add(center, (x, y, z))

        nx = ux / radii[0]
        ny = uy / radii[1]
        nz = uz / radii[2]

        nx, ny = Vector(nx, ny).rotate(tilt)

        add_point(
            position,
            (nx, ny, nz),
            part
        )


# Left ventricle
ellipsoid(
    (0.28, -0.42, 0.02),
    (0.72, 1.18, 0.62),
    1900,
    "ventricle",
    -20
)

# Right ventricle
ellipsoid(
    (-0.38, -0.18, 0.30),
    (0.65, 0.94, 0.50),
    1300,
    "ventricle",
    15
)

# Right atrium
ellipsoid(
    (-0.60, 0.64, -0.03),
    (0.46, 0.53, 0.47),
    700,
    "atrium",
    10
)

# Left atrium
ellipsoid(
    (0.48, 0.67, -0.25),
    (0.48, 0.48, 0.43),
    650,
    "atrium",
    -10
)

# Atrial appendages
ellipsoid(
    (-0.84, 0.75, 0.30),
    (0.25, 0.32, 0.25),
    280,
    "atrium",
    25
)

ellipsoid(
    (0.68, 0.80, 0.22),
    (0.25, 0.28, 0.23),
    280,
    "atrium",
    -25
)


# Remove surfaces hidden inside other chambers
def inside_chamber(point, chamber):
    center, radii, tilt, part = chamber

    x = point[0] - center[0]
    y = point[1] - center[1]
    z = point[2] - center[2]

    x, y = Vector(x, y).rotate(-tilt)

    value = (
        (x / radii[0]) ** 2
        + (y / radii[1]) ** 2
        + (z / radii[2]) ** 2
    )

    return value < 0.90


heart_points = [
    point for point in heart_points
    if not any(
        inside_chamber(point[0], chamber)
        for chamber in chambers
    )
]


# -------------------- Blood Vessel Geometry --------------------

def bezier(a, b, c, d, t):
    u = 1 - t

    return tuple(
        u**3 * a[i]
        + 3 * u*u*t * b[i]
        + 3 * u*t*t * c[i]
        + t**3 * d[i]
        for i in range(3)
    )


def vessel(a, b, c, d, radius,
           length_steps=40, ring_steps=22,
           taper=0.15, shade=1):

    for i in range(length_steps + 1):

        t = i / length_steps

        center = bezier(a, b, c, d, t)

        before = bezier(
            a, b, c, d, max(0, t - 0.001)
        )

        after = bezier(
            a, b, c, d, min(1, t + 0.001)
        )

        tangent = normalize(tuple(
            after[j] - before[j]
            for j in range(3)
        ))

        reference = (0, 0, 1)

        if abs(tangent[2]) > 0.95:
            reference = (1, 0, 0)

        u = normalize(cross(tangent, reference))
        v = normalize(cross(tangent, u))

        r = radius * (1 - taper * t)

        for j in range(ring_steps):

            angle = j / ring_steps * TAU

            normal = add(
                multiply(u, math.cos(angle)),
                multiply(v, math.sin(angle))
            )

            position = add(
                center,
                multiply(normal, r)
            )

            add_point(
                position,
                normal,
                "vessel",
                shade
            )


# -------------------- Aorta --------------------

vessel(
    (0.10, 0.48, -0.04),
    (0.05, 1.95, -0.10),
    (1.12, 2.02, -0.18),
    (0.85, 0.65, -0.55),
    0.27,
    65, 26
)

# Brachiocephalic artery
vessel(
    (0.18, 1.43, -0.10),
    (0.10, 1.78, -0.08),
    (-0.12, 1.95, -0.08),
    (-0.30, 2.12, -0.08),
    0.13,
    25, 15
)

# Left common carotid artery
vessel(
    (0.43, 1.62, -0.14),
    (0.40, 1.83, -0.14),
    (0.43, 2.00, -0.14),
    (0.40, 2.20, -0.14),
    0.10,
    25, 14
)

# Left subclavian artery
vessel(
    (0.70, 1.54, -0.20),
    (0.85, 1.75, -0.20),
    (1.00, 1.90, -0.20),
    (1.15, 2.02, -0.20),
    0.10,
    25, 14
)


# -------------------- Pulmonary Artery --------------------

vessel(
    (-0.22, 0.30, 0.42),
    (-0.25, 0.95, 0.58),
    (0.02, 1.45, 0.42),
    (0.25, 1.40, 0.12),
    0.23,
    42, 24
)

# Left pulmonary artery
vessel(
    (0.18, 1.38, 0.15),
    (0.48, 1.48, 0.12),
    (0.80, 1.36, -0.10),
    (1.10, 1.27, -0.30),
    0.17,
    30, 20
)

# Right pulmonary artery
vessel(
    (-0.12, 1.27, 0.25),
    (-0.42, 1.45, 0.08),
    (-0.80, 1.28, -0.10),
    (-1.10, 1.17, -0.25),
    0.17,
    30, 20
)


# -------------------- Vena Cava --------------------

vessel(
    (-0.65, 0.65, -0.10),
    (-0.78, 1.05, -0.14),
    (-0.78, 1.55, -0.16),
    (-0.73, 1.85, -0.16),
    0.23,
    38, 22,
    0.05
)

vessel(
    (-0.60, 0.30, -0.20),
    (-0.70, -0.05, -0.40),
    (-0.65, -0.45, -0.48),
    (-0.60, -0.85, -0.50),
    0.19,
    30, 20
)


# -------------------- Pulmonary Veins --------------------

for side in [-1, 1]:
    for offset in [0, 0.28]:

        vessel(
            (side * 0.40, 0.65 - offset, -0.35),
            (side * 0.65, 0.72 - offset, -0.55),
            (side * 0.95, 0.78 - offset, -0.60),
            (side * 1.15, 0.80 - offset, -0.65),
            0.12,
            25, 14
        )


# -------------------- Coronary Blood Vessels --------------------

vessel(
    (0.02, 0.70, 0.55),
    (-0.12, 0.12, 0.82),
    (0.12, -0.80, 0.63),
    (0.48, -1.48, 0.20),
    0.055,
    75, 10,
    0.65,
    1.25
)

vessel(
    (-0.06, 0.30, 0.70),
    (-0.40, 0.20, 0.82),
    (-0.65, -0.20, 0.65),
    (-0.78, -0.50, 0.35),
    0.04,
    40, 9,
    0.70,
    1.25
)

vessel(
    (0.10, -0.35, 0.72),
    (0.42, -0.30, 0.65),
    (0.70, -0.55, 0.48),
    (0.80, -0.80, 0.22),
    0.035,
    40, 9,
    0.70,
    1.25
)

vessel(
    (0.05, 0.58, 0.55),
    (0.48, 0.62, 0.58),
    (0.90, 0.20, 0.25),
    (0.85, -0.35, -0.15),
    0.045,
    45, 9,
    0.60,
    1.25
)


# -------------------- Celestial Space --------------------

background = pygame.Surface((WIDTH, HEIGHT))
background.fill((0, 0, 0))

for _ in range(6000):

    x = random.randrange(WIDTH)
    y = random.randrange(HEIGHT)

    brightness = random.randint(5, 32)

    background.set_at(
        (x, y),
        (brightness,) * 3
    )


stars = [
    (
        random.uniform(0, WIDTH),
        random.uniform(0, HEIGHT),
        random.uniform(0, TAU),
        random.uniform(0.5, 2)
    )
    for _ in range(230)
]


def draw_stars(time):

    for x, y, phase, size in stars:

        pulse = 0.5 + 0.5 * math.sin(
            time * 0.8 + phase
        )

        brightness = int(40 + pulse * 160)

        px = (x + time * 2) % WIDTH

        pygame.draw.circle(
            screen,
            (brightness,) * 3,
            (int(px), int(y)),
            max(1, int(size))
        )

        if size > 1.85 and pulse > 0.8:

            pygame.draw.aaline(
                screen,
                (brightness,) * 3,
                (px - 4, y),
                (px + 4, y)
            )

            pygame.draw.aaline(
                screen,
                (brightness,) * 3,
                (px, y - 4),
                (px, y + 4)
            )


# -------------------- Orbital Binary Rings --------------------

orbits = []

for ring in range(3):

    for i in range(180):

        angle = i / 180 * TAU
        radius = 2.05 + ring * 0.22

        orbits.append((
            radius * math.cos(angle),
            0,
            radius * math.sin(angle),
            random.choice(("0", "1")),
            ring
        ))


# -------------------- Perspective Projection --------------------

def project(x, y, z):

    perspective = 6 / (6 - z)

    scale = 172

    px = CX + x * scale * perspective
    py = CY - (y - 0.25) * scale * perspective

    return px, py, perspective


# -------------------- Smooth Cardiac Pulse --------------------

BPM = 72


def smooth_beat_curve(phase, peak, rise_width, fall_width):
    # Wrapped distance in [-0.5, 0.5] prevents any jump at phase 0/1
    d = ((phase - peak + 0.5) % 1.0) - 0.5
    width = rise_width if d < 0 else fall_width
    return math.exp(-((d / width) ** 2))


def cardiac_pulse(time):
    phase = (time * BPM / 60.0) % 1.0

    # Atria contract gently just before the ventricles
    atrial = smooth_beat_curve(phase, 0.14, 0.075, 0.13)

    # Ventricles: smooth systolic squeeze + soft diastolic relaxation + gentle dicrotic wave
    ventricular = (
        smooth_beat_curve(phase, 0.27, 0.085, 0.17)
        + 0.24 * smooth_beat_curve(phase, 0.48, 0.085, 0.16)
    )

    # Vessels gently expand slightly after ventricular ejection
    vessel_recoil = smooth_beat_curve(phase, 0.35, 0.095, 0.20)

    return ventricular, atrial, vessel_recoil


# -------------------- Render Anatomical Heart --------------------

def calculate_heart(time, v_pulse, a_pulse, ves_pulse):

    scene = []

    ax = 0.10 + math.sin(time * 0.2) * 0.08
    ay = time * 0.30
    az = -0.10

    trig = get_rot_trig(ax, ay, az)
    light = normalize((-0.45, 0.65, 1))

    v_contraction = 1 - v_pulse * 0.062
    a_contraction = 1 - a_pulse * 0.032
    ves_expansion = 1 + ves_pulse * 0.014
    y_contraction = 1 - v_pulse * 0.022

    for position, normal, digit, phase, part, shade in heart_points:

        x, y, z = position

        if part == "ventricle":
            contraction = v_contraction
        elif part == "atrium":
            contraction = a_contraction
        else:
            contraction = ves_expansion

        x *= contraction
        z *= contraction
        y *= y_contraction

        rx, ry, rz = rotate_fast(x, y, z, trig)
        nx, ny, nz = rotate_fast(normal[0], normal[1], normal[2], trig)

        # Hide back-facing surface digits
        if nz < -0.15:
            continue

        px, py, perspective = project(
            rx, ry, rz
        )

        lighting = max(
            0,
            nx * light[0]
            + ny * light[1]
            + nz * light[2]
        )

        shimmer = 0.5 + 0.5 * math.sin(
            time * 1.5 + phase
        )

        brightness = (
            40 + lighting * 185 + shimmer * 25
        ) * shade

        brightness += v_pulse * 18

        size = 10.5 * perspective

        current_digit = digit

        if math.sin(time * 2 + phase) > 0.995:
            current_digit = (
                "0" if digit == "1" else "1"
            )

        scene.append((
            rz,
            current_digit,
            px,
            py,
            size,
            brightness
        ))

    return scene


def calculate_orbits(time):

    scene = []

    ring_trigs = [
        get_rot_trig(
            0.30 + ring * 0.12,
            time * 0.10,
            -0.35 + ring * 0.18
        )
        for ring in range(3)
    ]

    for x, y, z, digit, ring in orbits:

        rx, ry, rz = rotate_fast(x, y, z, ring_trigs[ring])

        px, py, perspective = project(
            rx, ry, rz
        )

        brightness = 45 + max(0, rz) * 22

        scene.append((
            rz,
            digit,
            px,
            py,
            9 * perspective,
            brightness
        ))

    return scene


# -------------------- ECG Animation --------------------

def ecg_wave(t):

    t %= 1

    return (
        0.12 * math.exp(-((t - 0.15) / 0.05)**2)
        - 0.20 * math.exp(-((t - 0.29) / 0.025)**2)
        + 1.00 * math.exp(-((t - 0.34) / 0.018)**2)
        - 0.35 * math.exp(-((t - 0.39) / 0.025)**2)
        + 0.22 * math.exp(-((t - 0.62) / 0.08)**2)
    )


def draw_ecg(time):

    points = []

    for i in range(260):

        x = CX - 130 + i

        phase = (
            i / 130 - time * BPM / 60
        )

        y = HEIGHT - 75 - ecg_wave(phase) * 28

        points.append((x, y))

    pygame.draw.aalines(
        screen,
        (155, 155, 155),
        False,
        points
    )


# -------------------- Typography --------------------

title_font = pygame.font.SysFont("consolas", 27)
small_font = pygame.font.SysFont("consolas", 12)

title = title_font.render(
    "C A R D I A C",
    True,
    (230, 230, 230)
)

subtitle = small_font.render(
    "THE ANATOMY OF LIFE",
    True,
    (115, 115, 115)
)

footer = small_font.render(
    "72 BPM  /  BIOLOGICAL SIGNAL  /  01001100",
    True,
    (100, 100, 100)
)


# -------------------- Main Animation --------------------

running = True
paused = False
fullscreen = False
show_orbits = True

time = 0.0
smooth_v = 0.0
smooth_a = 0.0
smooth_ves = 0.0

while running:

    dt = min(clock.tick(FPS) / 1000, 0.05)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_SPACE:
                paused = not paused

            elif event.key == pygame.K_r:
                time = 0.0
                smooth_v = smooth_a = smooth_ves = 0.0

            elif event.key == pygame.K_o:
                show_orbits = not show_orbits

            elif event.key == pygame.K_s:
                pygame.image.save(
                    screen,
                    "cardiac.png"
                )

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

    if not paused:
        time += dt
        target_v, target_a, target_ves = cardiac_pulse(time)
        blend = 1.0 - math.exp(-dt * 14.0)
        smooth_v += (target_v - smooth_v) * blend
        smooth_a += (target_a - smooth_a) * blend
        smooth_ves += (target_ves - smooth_ves) * blend

    screen.blit(background, (0, 0))

    draw_stars(time)

    scene = calculate_heart(time, smooth_v, smooth_a, smooth_ves)

    if show_orbits:
        scene.extend(calculate_orbits(time))

    scene.sort(key=lambda point: point[0])

    for depth, digit, x, y, size, brightness in scene:

        draw_digit(
            digit,
            x,
            y,
            size,
            brightness
        )

    draw_ecg(time)

    screen.blit(
        title,
        (CX - title.get_width() // 2, 35)
    )

    screen.blit(
        subtitle,
        (CX - subtitle.get_width() // 2, 75)
    )

    screen.blit(
        footer,
        (
            CX - footer.get_width() // 2,
            HEIGHT - 35
        )
    )

    pygame.display.flip()

pygame.quit()