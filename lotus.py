import pygame
import math
import random

pygame.init()

# ============================================================
#                   WINDOW CONFIGURATION
# ============================================================

WIDTH, HEIGHT = 1200, 850

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Lotus - A Dream Beneath the Moon")

clock = pygame.time.Clock()

Vector = pygame.Vector2

CX = WIDTH // 2
CY = 535

TAU = math.tau
PI = math.pi

BLOOM_DURATION = 12
FPS = 60

random.seed(42)


# ============================================================
#                      HELPER FUNCTIONS
# ============================================================

def clamp(value):
    return max(0, min(1, value))


def mix(a, b, t):
    t = clamp(t)

    return tuple(
        int(x + (y - x) * t)
        for x, y in zip(a, b)
    )


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def smoother(t):
    t = clamp(t)
    return t**3 * (t * (t * 6 - 15) + 10)


def point(x, y):
    return int(x), int(y)


def make_glow(radius, color, strength=100, power=2):

    surface = pygame.Surface(
        (radius * 2, radius * 2),
        pygame.SRCALPHA
    )

    for r in range(radius, 0, -1):

        alpha = int(
            strength * (1 - r / radius)**power
        )

        pygame.draw.circle(
            surface,
            (*color, alpha),
            (radius, radius),
            r
        )

    return surface


def draw_glow(surface, glow, x, y, alpha=255):

    glow.set_alpha(int(max(0, min(255, alpha))))

    surface.blit(
        glow,
        (
            int(x - glow.get_width() / 2),
            int(y - glow.get_height() / 2)
        )
    )


# ============================================================
#                       LIGHTING SYSTEM
# ============================================================

pink_glow = make_glow(
    410, (255, 45, 165), 105, 2.5
)

purple_glow = make_glow(
    470, (125, 55, 255), 75, 2
)

gold_glow = make_glow(
    130, (255, 175, 45), 150, 2
)

moon_glow = make_glow(
    270, (150, 180, 255), 105, 2
)

moon_inner_glow = make_glow(
    115, (215, 230, 255), 140, 2
)

firefly_glow = make_glow(
    22, (255, 205, 75), 150
)

pollen_glow = make_glow(
    12, (255, 185, 85), 160
)

star_glow = make_glow(
    12, (185, 210, 255), 115
)

water_glow = make_glow(
    330, (35, 95, 170), 65
)


# ============================================================
#                       NIGHT SKY
# ============================================================

background = pygame.Surface((WIDTH, HEIGHT))

HORIZON = 455

for y in range(HEIGHT):

    if y < HORIZON:

        t = y / HORIZON

        color = mix(
            (2, 3, 16),
            (32, 20, 70),
            t**1.5
        )

    else:

        t = (y - HORIZON) / (HEIGHT - HORIZON)

        color = mix(
            (15, 31, 60),
            (2, 6, 18),
            t
        )

    pygame.draw.line(
        background,
        color,
        (0, y),
        (WIDTH, y)
    )


# Atmospheric mist

mist = pygame.Surface(
    (WIDTH, HEIGHT),
    pygame.SRCALPHA
)

for i in range(35):

    x = random.randint(-200, WIDTH)
    y = random.randint(300, HORIZON)

    width = random.randint(150, 500)
    height = random.randint(12, 55)

    pygame.draw.ellipse(
        mist,
        (100, 85, 175, random.randint(3, 9)),
        (x, y, width, height)
    )

background.blit(mist, (0, 0))


# ============================================================
#                        STARRY SKY
# ============================================================

stars = []

for _ in range(250):

    stars.append(
        (
            random.randint(0, WIDTH),
            random.randint(0, HORIZON - 25),
            random.uniform(0, TAU),
            random.uniform(0.4, 1.8),
            random.choice([1, 1, 1, 1, 2])
        )
    )


def draw_stars(surface, time):

    for x, y, phase, speed, radius in stars:

        pulse = (
            0.5 + 0.5 * math.sin(time * speed + phase)
        )

        brightness = int(65 + 175 * pulse)

        color = (
            int(brightness * 0.88),
            int(brightness * 0.94),
            min(255, brightness + 20)
        )

        if radius == 2:

            draw_glow(
                surface,
                star_glow,
                x, y,
                65 + pulse * 150
            )

        pygame.draw.circle(
            surface,
            color,
            (x, y),
            radius
        )

        if radius == 2 and pulse > 0.88:

            length = int(2 + 4 * pulse)

            pygame.draw.aaline(
                surface,
                color,
                (x - length, y),
                (x + length, y)
            )

            pygame.draw.aaline(
                surface,
                color,
                (x, y - length),
                (x, y + length)
            )


# ============================================================
#                       SHOOTING STARS
# ============================================================

def draw_shooting_star(surface, time):

    cycle = time % 9

    if cycle > 1.5:
        return

    progress = cycle / 1.5

    x = 140 + progress * 570
    y = 35 + progress * 220

    visibility = math.sin(progress * PI)

    for i in range(55):

        t = i / 55

        px = x - i * 3
        py = y - i * 1.15

        color = mix(
            (8, 8, 27),
            (235, 240, 255),
            (1 - t)**2 * visibility
        )

        pygame.draw.circle(
            surface,
            color,
            point(px, py),
            1
        )

    draw_glow(
        surface,
        star_glow,
        x, y,
        255 * visibility
    )


# ============================================================
#                        MOON
# ============================================================

MX, MY = 965, 145

moon = pygame.Surface(
    (150, 150),
    pygame.SRCALPHA
)

for r in range(62, 0, -1):

    t = 1 - r / 62

    color = mix(
        (175, 193, 230),
        (255, 253, 245),
        t**0.55
    )

    pygame.draw.circle(
        moon,
        color,
        (75, 75),
        r
    )

moon_texture = pygame.Surface(
    (150, 150),
    pygame.SRCALPHA
)

for _ in range(85):

    angle = random.uniform(0, TAU)
    radius = random.uniform(0, 48)

    x = 75 + math.cos(angle) * radius
    y = 75 + math.sin(angle) * radius

    pygame.draw.circle(
        moon_texture,
        (125, 145, 180, random.randint(6, 20)),
        point(x, y),
        random.randint(2, 9)
    )

moon.blit(moon_texture, (0, 0))


def draw_moon(surface, time):

    pulse = 220 + 25 * math.sin(time * 0.5)

    draw_glow(
        surface, moon_glow,
        MX, MY, pulse
    )

    draw_glow(
        surface, moon_inner_glow,
        MX, MY, 220
    )

    surface.blit(
        moon,
        (MX - 75, MY - 75)
    )


# ============================================================
#                    DISTANT MOUNTAINS
# ============================================================

mountains = pygame.Surface(
    (WIDTH, HEIGHT),
    pygame.SRCALPHA
)

for layer in range(3):

    points = [(0, HORIZON)]

    for x in range(0, WIDTH + 10, 10):

        y = (
            HORIZON
            - 65
            + layer * 23
            + math.sin(x * 0.009 + layer) * 23
            + math.sin(x * 0.021 + layer * 4) * 12
            + math.sin(x * 0.047) * 5
        )

        points.append((x, int(y)))

    points.append((WIDTH, HORIZON))

    colors = [
        (28, 25, 65, 160),
        (17, 22, 53, 210),
        (8, 17, 38, 245)
    ]

    pygame.draw.polygon(
        mountains,
        colors[layer],
        points
    )


# ============================================================
#                     LOTUS LEAVES
# ============================================================

def create_leaf(rx, ry, angle):

    size = rx * 2 + 40

    leaf = pygame.Surface(
        (size, size),
        pygame.SRCALPHA
    )

    center = Vector(size / 2, size / 2)

    def leaf_point(theta, scale=1):

        variation = (
            1
            + 0.025 * math.sin(theta * 7)
            + 0.015 * math.cos(theta * 11)
        )

        p = Vector(
            rx * math.cos(theta),
            ry * math.sin(theta)
        )

        p *= scale * variation

        p = p.rotate(angle)

        return center + p

    for i in range(35):

        scale = 1 - i / 36

        points = []

        for j in range(101):

            theta = 0.28 + j / 100 * (TAU - 0.56)

            points.append(
                leaf_point(theta, scale)
            )

        points.append(center)

        color = mix(
            (5, 38, 43),
            (38, 112, 83),
            i / 35
        )

        pygame.draw.polygon(
            leaf,
            color,
            points
        )

    # Leaf veins

    for i in range(20):

        theta = 0.35 + i / 20 * (TAU - 0.7)

        end = leaf_point(theta, 0.96)

        pygame.draw.aaline(
            leaf,
            (42, 105, 85),
            center,
            end
        )

    # Illuminated outline

    edge = [
        leaf_point(
            0.28 + i / 100 * (TAU - 0.56)
        )
        for i in range(101)
    ]

    pygame.draw.aalines(
        leaf,
        (65, 139, 117),
        False,
        edge
    )

    # Water droplets

    for _ in range(14):

        theta = random.uniform(0.5, TAU - 0.5)
        scale = random.uniform(0.15, 0.82)

        p = leaf_point(theta, scale)

        radius = random.randint(2, 5)

        pygame.draw.circle(
            leaf,
            (14, 55, 58),
            point(p.x + 1, p.y + 2),
            radius
        )

        pygame.draw.circle(
            leaf,
            (100, 178, 165),
            point(p.x, p.y),
            radius
        )

        pygame.draw.circle(
            leaf,
            (225, 255, 245),
            point(p.x - 1, p.y - 1),
            1
        )

    return leaf


leaves = [
    (create_leaf(185, 48, -8), 325, 588, 0),
    (create_leaf(195, 50, 8), 870, 605, 1),
    (create_leaf(135, 35, -5), 445, 665, 2),
    (create_leaf(100, 25, 6), 1030, 515, 3),
    (create_leaf(90, 24, -6), 135, 535, 4)
]


def draw_leaves(surface, time):

    for leaf, x, y, phase in leaves:

        floating = math.sin(time * 0.65 + phase) * 3

        rect = leaf.get_rect(
            center=(int(x), int(y + floating))
        )

        surface.blit(leaf, rect)


# ============================================================
#                  SILK PETAL GENERATOR
# ============================================================

def create_petal(length, width, base, middle, tip):

    padding = 8

    surface = pygame.Surface(
        (width * 2 + padding * 2,
         length + padding * 2),
        pygame.SRCALPHA
    )

    center = width + padding

    left_edge = []
    right_edge = []

    # Generate the petal texture once

    for y in range(length + 1):

        t = 1 - y / length

        profile = max(
            0,
            math.sin(PI * t)
        )**0.78

        half_width = (
            width
            * profile
            * (1.12 - 0.32 * t)
        )

        curve = (
            width * 0.055
            * math.sin(PI * t)
        )

        cx = center + curve

        left = int(cx - half_width)
        right = int(cx + half_width)

        py = y + padding

        left_edge.append((left, py))
        right_edge.append((right, py))

        if t < 0.55:

            color = mix(
                base,
                middle,
                smooth(t / 0.55)
            )

        else:

            color = mix(
                middle,
                tip,
                smooth((t - 0.55) / 0.45)
            )

        for x in range(left, right + 1):

            u = (x - cx) / max(1, half_width)

            # Soft centre highlight

            highlight = math.exp(
                -((u + 0.18) ** 2) * 5
            )

            # Gentle shadows near edges

            shadow = abs(u)**2.5

            # Fine silk-like texture

            silk = (
                math.sin(u * 32 + t * 3)
                * 0.018
            )

            brightness = (
                0.82
                + highlight * 0.22
                - shadow * 0.12
                + silk
            )

            final_color = tuple(
                max(0, min(255, int(c * brightness)))
                for c in color
            )

            # Pearly illuminated rim

            rim = abs(u)**12

            final_color = mix(
                final_color,
                (255, 222, 243),
                rim * 0.52
            )

            surface.set_at(
                (x, py),
                final_color
            )

    # Delicate edges

    pygame.draw.aalines(
        surface,
        mix(tip, (255, 245, 252), 0.65),
        False,
        left_edge
    )

    pygame.draw.aalines(
        surface,
        mix(middle, tip, 0.75),
        False,
        right_edge
    )

    # Transparent veins

    veins = pygame.Surface(
        surface.get_size(),
        pygame.SRCALPHA
    )

    for side in [-1, 1]:

        for vein in range(1, 7):

            points = []

            for i in range(45):

                t = 0.04 + i / 44 * 0.91

                profile = (
                    math.sin(PI * t)**0.78
                )

                w = (
                    width
                    * profile
                    * (1.12 - 0.32 * t)
                )

                x = (
                    center
                    + width * 0.055 * math.sin(PI * t)
                    + side * w * vein / 7
                    * (0.75 + 0.25 * t)
                )

                y = padding + length * (1 - t)

                points.append(point(x, y))

            pygame.draw.aalines(
                veins,
                (255, 225, 245, 26),
                False,
                points
            )

    surface.blit(veins, (0, 0))

    return surface


# ============================================================
#                    PETAL COLOUR PALETTE
# ============================================================

petal_textures = [

    create_petal(
        315, 68,
        (65, 9, 85),
        (164, 48, 170),
        (245, 163, 237)
    ),

    create_petal(
        285, 75,
        (100, 12, 95),
        (218, 53, 153),
        (255, 187, 228)
    ),

    create_petal(
        245, 78,
        (140, 16, 100),
        (245, 76, 161),
        (255, 211, 235)
    ),

    create_petal(
        205, 72,
        (170, 24, 105),
        (255, 105, 175),
        (255, 224, 241)
    ),

    create_petal(
        155, 63,
        (185, 35, 110),
        (255, 130, 185),
        (255, 232, 245)
    ),

    create_petal(
        105, 48,
        (205, 50, 125),
        (255, 155, 200),
        (255, 242, 250)
    )
]


# ============================================================
#                   ANIMATED PETAL
# ============================================================

def draw_petal(
        surface,
        texture,
        x,
        y,
        angle,
        opening,
        time,
        phase,
        size=1):

    sway = (
        math.sin(time * 0.85 + phase)
        * 1.1
        * opening
    )

    final_angle = (
        angle * opening + sway
    )

    width_factor = (
        0.23 + 0.77 * opening
    )

    length_factor = (
        0.78 + 0.22 * opening
    )

    w = max(
        2,
        int(texture.get_width() * width_factor * size)
    )

    h = max(
        2,
        int(texture.get_height() * length_factor * size)
    )

    scaled = pygame.transform.smoothscale(
        texture,
        (w, h)
    )

    rotated = pygame.transform.rotozoom(
        scaled,
        -final_angle,
        1
    )

    # Keep the petal anchored at its base

    offset = Vector(
        0,
        -h / 2 + 8 * length_factor * size
    )

    offset = offset.rotate(final_angle)

    rect = rotated.get_rect(
        center=point(
            x + offset.x,
            y + offset.y
        )
    )

    surface.blit(rotated, rect)


# ============================================================
#                     GOLDEN CENTRE
# ============================================================

def draw_center(surface, x, y, progress, time):

    opening = smooth(
        (progress - 0.45) / 0.45
    )

    if opening <= 0:
        return

    center_y = y - 64

    draw_glow(
        surface,
        gold_glow,
        x,
        center_y,
        opening * 235
    )

    # Golden filaments

    for i in range(72):

        angle = i * 2.399963

        radius = (
            38 + 18 * math.sin(i * 2.3)
        ) * opening

        px = x + math.cos(angle) * radius

        py = (
            center_y
            + math.sin(angle) * radius * 0.35
            - (8 + 11 * math.sin(i)) * opening
        )

        pygame.draw.aaline(
            surface,
            (235, 145, 50),
            point(x, center_y + 20),
            point(px, py)
        )

        brightness = (
            0.5 + 0.5 * math.sin(time * 2 + i)
        )

        color = mix(
            (255, 150, 35),
            (255, 245, 155),
            brightness
        )

        pygame.draw.circle(
            surface,
            color,
            point(px, py),
            3
        )

        pygame.draw.circle(
            surface,
            (255, 250, 200),
            point(px - 1, py - 1),
            1
        )

    # Golden seed spiral

    for i in range(110):

        angle = i * 2.399963

        radius = (
            math.sqrt(i / 110)
            * 35
            * opening
        )

        px = x + math.cos(angle) * radius

        py = (
            center_y
            + math.sin(angle) * radius * 0.46
        )

        color = mix(
            (220, 110, 20),
            (255, 238, 125),
            0.5 + 0.5 * math.sin(i + time)
        )

        pygame.draw.circle(
            surface,
            color,
            point(px, py),
            3
        )


# ============================================================
#                      COMPLETE LOTUS
# ============================================================

def draw_lotus(surface, progress, time, x, y):

    layers = [

        (
            0,
            [-68, 68, -51, 51, -34, 34, -17, 17, 0],
            0.00,
            0.72
        ),

        (
            1,
            [-88, 88, -67, 67, -46, 46, -24, 24, 0],
            0.08,
            0.73
        ),

        (
            2,
            [-99, 99, -80, 80, -60, 60, -39, 39, -18, 18],
            0.17,
            0.72
        ),

        (
            3,
            [-105, 105, -87, 87, -68, 68, -48, 48],
            0.26,
            0.69
        )
    ]

    for index, angles, delay, duration in layers:

        for i, angle in enumerate(angles):

            offset = abs(angle) / 1500

            opening = smoother(
                (progress - delay - offset)
                / duration
            )

            size = (
                1 - abs(angle) * 0.0009
            )

            draw_petal(
                surface,
                petal_textures[index],
                x,
                y,
                angle,
                opening,
                time,
                i * 0.73 + index,
                size
            )

    draw_center(
        surface,
        x, y,
        progress,
        time
    )

    # Front-facing petals

    front = smoother(
        (progress - 0.36) / 0.64
    )

    for i, angle in enumerate(
        [-108, 108, -88, 88, -68, 68]
    ):

        draw_petal(
            surface,
            petal_textures[4],
            x,
            y + 5,
            angle,
            front,
            time,
            i * 0.8
        )

    # Small inner petals

    inner = smoother(
        (progress - 0.48) / 0.52
    )

    for i, angle in enumerate(
        [-88, 88, -64, 64, -42, 42]
    ):

        draw_petal(
            surface,
            petal_textures[5],
            x,
            y + 8,
            angle,
            inner,
            time,
            i * 1.25,
            0.82
        )


# ============================================================
#                     WATER REFLECTION
# ============================================================

water_overlay = pygame.Surface(
    (WIDTH, HEIGHT),
    pygame.SRCALPHA
)


def draw_reflection(surface, flower, time, base_y):

    base_y = int(base_y + 48)

    source = flower.subsurface(
        (CX - 360, base_y - 400, 720, 400)
    )

    reflection = pygame.transform.flip(
        source,
        False,
        True
    )

    reflection = pygame.transform.smoothscale(
        reflection,
        (720, 265)
    )

    for y in range(0, 264, 3):

        strip = reflection.subsurface(
            (0, y, 720, 3)
        ).copy()

        wave = (
            math.sin(y * 0.12 + time * 2.1) * 5
            + math.sin(y * 0.055 + time * 1.5) * 8
            + math.sin(y * 0.31 + time) * 2
        )

        fade = (1 - y / 265)**1.4

        alpha = int(
            100 * fade
            * (0.8 + 0.2 * math.sin(y * 0.3 + time))
        )

        strip.set_alpha(alpha)

        surface.blit(
            strip,
            (
                int(CX - 360 + wave),
                base_y + y
            )
        )


# ============================================================
#                     WATER RIPPLES
# ============================================================

def draw_water(surface, time):

    water_overlay.fill((0, 0, 0, 0))

    # Expanding circular ripples

    for i in range(12):

        phase = (
            time * 0.085 + i / 12
        ) % 1

        radius = 40 + phase * 560

        alpha = int(
            85 * (1 - phase)**1.3
        )

        rect = pygame.Rect(
            int(CX - radius),
            int(CY + 48 - radius * 0.155),
            int(radius * 2),
            int(radius * 0.31)
        )

        pygame.draw.ellipse(
            water_overlay,
            (145, 135, 225, alpha),
            rect,
            1
        )

    # Moonlight reflection

    for i in range(100):

        y = HORIZON + i * 4

        x = (
            MX
            + math.sin(i * 1.8 + time) * 15
            + math.cos(i * 0.7 + time) * 12
        )

        width = (
            15 + i * 0.75
        ) * (
            0.5 + 0.5 * math.sin(i * 3.7 + time * 1.8)
        )

        alpha = int(
            max(0, 85 - i * 0.7)
        )

        pygame.draw.line(
            water_overlay,
            (180, 205, 255, alpha),
            point(x - width, y),
            point(x + width, y),
            2
        )

    # Pink light beneath the lotus

    for i in range(65):

        y = CY + 40 + i * 4

        x = (
            CX + math.sin(i * 2.1 + time) * 65
        )

        width = (
            15 + 65
            * (0.5 + 0.5 * math.sin(time + i))
        )

        alpha = int(
            42 * (1 - i / 65)
        )

        pygame.draw.line(
            water_overlay,
            (245, 100, 200, alpha),
            point(x - width, y),
            point(x + width, y)
        )

    surface.blit(water_overlay, (0, 0))


# ============================================================
#                       FIREFLIES
# ============================================================

fireflies = []

for _ in range(65):

    fireflies.append(
        (
            random.uniform(0, WIDTH),
            random.uniform(140, HEIGHT - 50),
            random.uniform(0, TAU),
            random.uniform(0.3, 1.2),
            random.uniform(15, 55)
        )
    )


def draw_fireflies(surface, time):

    for x, y, phase, speed, distance in fireflies:

        px = (
            x + math.sin(time * speed + phase)
            * distance
        )

        py = (
            y + math.cos(time * speed * 0.7 + phase)
            * distance * 0.7
        )

        pulse = (
            0.5 + 0.5
            * math.sin(time * 1.8 + phase)
        )**2

        if pulse < 0.12:
            continue

        draw_glow(
            surface,
            firefly_glow,
            px, py,
            pulse * 255
        )

        color = mix(
            (105, 75, 30),
            (255, 242, 160),
            pulse
        )

        pygame.draw.circle(
            surface,
            color,
            point(px, py),
            2 if pulse > 0.65 else 1
        )


# ============================================================
#                    FLOATING GOLDEN POLLEN
# ============================================================

pollen = []

for _ in range(85):

    pollen.append(
        (
            random.uniform(0, 1),
            random.uniform(-1, 1),
            random.uniform(0.07, 0.16),
            random.uniform(0, TAU),
            random.uniform(80, 230)
        )
    )


def draw_pollen(surface, time, progress, x, y):

    strength = smooth(
        (progress - 0.48) / 0.4
    )

    if strength <= 0:
        return

    for offset, direction, speed, phase, height in pollen:

        life = (
            time * speed + offset
        ) % 1

        px = (
            x
            + direction * (25 + life * 140)
            + math.sin(time + phase + life * 5) * 18
        )

        py = (
            y - 65
            - life * height
        )

        alpha = (
            math.sin(PI * life)
            * strength
        )

        draw_glow(
            surface,
            pollen_glow,
            px, py,
            alpha * 220
        )

        if alpha > 0.3:

            color = mix(
                (150, 80, 65),
                (255, 238, 155),
                alpha
            )

            pygame.draw.circle(
                surface,
                color,
                point(px, py),
                1
            )


# ============================================================
#                     FALLING PETALS
# ============================================================

falling_petals = []

for _ in range(12):

    falling_petals.append(
        (
            random.uniform(0, WIDTH),
            random.uniform(0, HEIGHT),
            random.uniform(10, 24),
            random.uniform(0, TAU),
            random.uniform(0.6, 1.4)
        )
    )


def draw_falling_petals(surface, time):

    for x, y, speed, phase, size in falling_petals:

        py = (
            y + time * speed
        ) % (HEIGHT + 80) - 40

        px = (
            x
            + math.sin(time * 0.6 + phase) * 65
        )

        angle = time * 1.3 + phase

        length = 10 * size

        width = (
            2 + 3 * abs(math.cos(angle))
        ) * size

        direction = Vector(
            math.cos(angle),
            math.sin(angle)
        )

        normal = Vector(
            -direction.y,
            direction.x
        )

        center = Vector(px, py)

        points = [
            center - direction * length,
            center + normal * width,
            center + direction * length,
            center - normal * width
        ]

        pygame.draw.polygon(
            surface,
            (185, 85, 145),
            points
        )

        pygame.draw.aaline(
            surface,
            (245, 155, 200),
            points[0],
            points[2]
        )


# ============================================================
#                   CINEMATIC VIGNETTE
# ============================================================

vignette = pygame.Surface(
    (WIDTH, HEIGHT),
    pygame.SRCALPHA
)

for i in range(150):

    alpha = int(
        85 * (1 - i / 150)**2
    )

    pygame.draw.rect(
        vignette,
        (0, 0, 10, alpha),
        (i, i, WIDTH - 2 * i, HEIGHT - 2 * i),
        1
    )


# ============================================================
#                        TYPOGRAPHY
# ============================================================

title_font = pygame.font.SysFont(
    "georgia",
    43,
    italic=True
)

subtitle_font = pygame.font.SysFont(
    "georgia",
    17,
    italic=True
)

title = title_font.render(
    "L  O  T  U  S",
    True,
    (255, 218, 240)
)

subtitle = subtitle_font.render(
    "A dream beneath the moon",
    True,
    (190, 175, 220)
)


def draw_title(surface, time):

    alpha = int(
        255 * smooth(time / 2.5)
    )

    title.set_alpha(alpha)
    subtitle.set_alpha(int(alpha * 0.85))

    surface.blit(
        title,
        (
            CX - title.get_width() // 2,
            42
        )
    )

    surface.blit(
        subtitle,
        (
            CX - subtitle.get_width() // 2,
            105
        )
    )

    if alpha > 200:

        pygame.draw.aaline(
            surface,
            (130, 90, 150),
            (CX - 170, 116),
            (CX - 125, 116)
        )

        pygame.draw.aaline(
            surface,
            (130, 90, 150),
            (CX + 125, 116),
            (CX + 170, 116)
        )

        for direction in [-1, 1]:

            x = CX + direction * 175

            pygame.draw.polygon(
                surface,
                (220, 165, 205),
                [
                    (x, 112),
                    (x + 4, 116),
                    (x, 120),
                    (x - 4, 116)
                ]
            )


# ============================================================
#                     MAIN ANIMATION
# ============================================================

flower = pygame.Surface(
    (WIDTH, HEIGHT),
    pygame.SRCALPHA
)

running = True
fullscreen = False
paused = False
show_title = True

time = 0
bloom_time = 0

while running:

    dt = min(clock.tick(FPS) / 1000, 0.05)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_SPACE:
                bloom_time = 0
                paused = False

            elif event.key == pygame.K_p:
                paused = not paused

            elif event.key == pygame.K_t:
                show_title = not show_title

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

            elif event.key == pygame.K_s:

                pygame.image.save(
                    screen,
                    "moonlit_lotus.png"
                )

                print("Screenshot saved!")

    if not paused:

        time += dt
        bloom_time += dt

    progress = clamp(
        bloom_time / BLOOM_DURATION
    )

    # Gentle floating motion

    flower_x = (
        CX + math.sin(time * 0.45) * 3
    )

    flower_y = (
        CY + math.sin(time * 0.8) * 4
    )

    # Background

    screen.blit(background, (0, 0))

    draw_stars(screen, time)
    draw_shooting_star(screen, time)
    draw_moon(screen, time)

    screen.blit(mountains, (0, 0))

    # Atmospheric lighting

    draw_glow(
        screen,
        purple_glow,
        CX,
        CY - 120,
        190
    )

    draw_glow(
        screen,
        pink_glow,
        flower_x,
        flower_y - 105,
        130 + 100 * progress
    )

    draw_glow(
        screen,
        water_glow,
        CX,
        CY + 120,
        170
    )

    # Water and leaves

    draw_water(screen, time)

    # Draw flower on transparent surface

    flower.fill((0, 0, 0, 0))

    draw_lotus(
        flower,
        progress,
        time,
        flower_x,
        flower_y
    )

    # Reflection behind the leaves

    draw_reflection(
        screen,
        flower,
        time,
        flower_y
    )

    draw_leaves(screen, time)

    # Main flower

    screen.blit(flower, (0, 0))

    # Magical particles

    draw_pollen(
        screen,
        time,
        progress,
        flower_x,
        flower_y
    )

    draw_fireflies(screen, time)
    draw_falling_petals(screen, time)

    # Cinematic finishing

    screen.blit(vignette, (0, 0))

    if show_title:
        draw_title(screen, time)

    pygame.display.flip()

pygame.quit()