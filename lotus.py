
import pygame
import turtle
import math
import random

pygame.init()

WIDTH, HEIGHT = 1200, 850
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Lotus - A Flower of Serenity")

clock = pygame.time.Clock()
Vector = turtle.Vec2D

CX, CY = WIDTH // 2, 510
TAU = math.tau
BLOOM_DURATION = 10

random.seed(42)


def mix(a, b, t):
    t = max(0, min(1, t))
    return tuple(int(x + (y - x) * t)
                 for x, y in zip(a, b))


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def bezier(a, b, c, d, t):
    u = 1 - t
    return (
        u**3 * a
        + 3 * u**2 * t * b
        + 3 * u * t**2 * c
        + t**3 * d
    )


# -------------------- Soft Lighting --------------------

def make_glow(radius, color, strength=100):
    surface = pygame.Surface(
        (radius * 2, radius * 2),
        pygame.SRCALPHA
    )

    for r in range(radius, 0, -1):
        alpha = int(
            strength * (1 - r / radius)**2
        )

        pygame.draw.circle(
            surface,
            (*color, alpha),
            (radius, radius),
            r
        )

    return surface


def draw_glow(surface, glow, x, y):
    surface.blit(
        glow,
        (
            int(x - glow.get_width() / 2),
            int(y - glow.get_height() / 2)
        )
    )


pink_glow = make_glow(340, (220, 40, 150), 75)
gold_glow = make_glow(100, (255, 180, 60), 100)
moon_glow = make_glow(170, (160, 180, 255), 65)
firefly_glow = make_glow(18, (255, 210, 90), 120)


# -------------------- Background --------------------

background = pygame.Surface((WIDTH, HEIGHT))

for y in range(HEIGHT):
    if y < CY:
        color = mix(
            (3, 5, 20),
            (25, 18, 55),
            y / CY
        )
    else:
        color = mix(
            (12, 27, 45),
            (2, 8, 18),
            (y - CY) / (HEIGHT - CY)
        )

    pygame.draw.line(
        background, color,
        (0, y), (WIDTH, y)
    )


stars = [
    (
        random.randint(0, WIDTH),
        random.randint(0, CY - 100),
        random.uniform(0, TAU),
        random.choice([1, 1, 1, 2])
    )
    for _ in range(160)
]


fireflies = [
    (
        random.uniform(0, WIDTH),
        random.uniform(120, HEIGHT - 80),
        random.uniform(0, TAU),
        random.uniform(0.3, 1.2)
    )
    for _ in range(55)
]


def draw_sky(surface, time):
    for x, y, phase, radius in stars:
        brightness = int(
            110 + 100 * math.sin(time * 1.3 + phase)
        )

        pygame.draw.circle(
            surface,
            (brightness, brightness,
             min(255, brightness + 35)),
            (x, y),
            radius
        )

    mx, my = 950, 145

    draw_glow(surface, moon_glow, mx, my)

    pygame.draw.circle(
        surface, (220, 226, 245),
        (mx, my), 58
    )

    pygame.draw.circle(
        surface, (236, 238, 250),
        (mx - 7, my - 7), 47
    )

    craters = [
        (-22, -15, 10),
        (20, 15, 13),
        (8, -28, 7),
        (-15, 25, 8)
    ]

    for x, y, r in craters:
        pygame.draw.circle(
            surface,
            (207, 214, 235),
            (mx + x, my + y),
            r
        )


# -------------------- Lotus Leaves --------------------

def draw_leaf(surface, x, y, rx, ry, angle):
    points = []

    for i in range(91):
        theta = 0.35 + i / 90 * (TAU - 0.7)

        point = Vector(
            rx * math.cos(theta),
            ry * math.sin(theta)
        ).rotate(angle)

        points.append(
            (int(x + point[0]), int(y + point[1]))
        )

    points.append((int(x), int(y)))

    pygame.draw.polygon(
        surface, (8, 43, 38), points
    )

    for layer in range(18):
        scale = 1 - layer / 22

        inner = [
            (
                int(x + (px - x) * scale),
                int(y + (py - y) * scale)
            )
            for px, py in points
        ]

        color = mix(
            (12, 65, 49),
            (65, 130, 82),
            layer / 22
        )

        pygame.draw.polygon(surface, color, inner)

    pygame.draw.aalines(
        surface, (65, 120, 90), True, points
    )

    for i in range(12):
        theta = 0.5 + i / 12 * (TAU - 1)

        end = Vector(
            rx * 0.92 * math.cos(theta),
            ry * 0.92 * math.sin(theta)
        ).rotate(angle)

        pygame.draw.aaline(
            surface,
            (46, 105, 73),
            (int(x), int(y)),
            (int(x + end[0]), int(y + end[1]))
        )


# -------------------- Petal Geometry --------------------

def petal(surface, angle, length, width,
          base_color, tip_color, opening,
          time, phase):

    sway = math.sin(time * 1.2 + phase) * 1.4

    angle = angle * opening + sway * opening
    width *= 0.20 + 0.80 * opening
    length *= 0.78 + 0.22 * opening

    curve = math.sin(math.radians(angle)) * 22

    origin = Vector(0, 0)
    tip = Vector(curve, -length)

    left1 = Vector(-width, -length * 0.25)
    left2 = Vector(
        -width * 0.95 + curve,
        -length * 0.83
    )

    right1 = Vector(width, -length * 0.22)
    right2 = Vector(
        width * 0.75 + curve,
        -length * 0.83
    )

    def transform(point):
        x, y = point.rotate(angle)
        return int(CX + x), int(CY + y)

    left = []
    right = []

    for i in range(45):
        t = i / 44

        left.append(
            bezier(origin, left1, left2, tip, t)
        )

        right.append(
            bezier(origin, right1, right2, tip, t)
        )

    outline = [
        transform(p)
        for p in left + right[::-1]
    ]

    pygame.draw.polygon(
        surface, base_color, outline
    )

    # Longitudinal gradient
    for i in range(44):
        t = i / 44

        brightness = math.sin(t * math.pi / 2)

        color = mix(
            base_color,
            tip_color,
            brightness
        )

        points = [
            transform(left[i]),
            transform(right[i]),
            transform(right[i + 1]),
            transform(left[i + 1])
        ]

        pygame.draw.polygon(
            surface, color, points
        )

    # Soft central highlight
    for layer in range(9):
        scale = 0.65 - layer * 0.06
        points = []

        for i in range(5, 43):
            center = (left[i] + right[i]) * 0.5
            point = center + (left[i] - center) * scale
            points.append(transform(point))

        for i in range(42, 4, -1):
            center = (left[i] + right[i]) * 0.5
            point = center + (right[i] - center) * scale
            points.append(transform(point))

        color = mix(
            base_color,
            tip_color,
            0.42 + layer * 0.045
        )

        pygame.draw.polygon(
            surface, color, points
        )

    # Illuminated edges
    pygame.draw.aalines(
        surface,
        mix(tip_color, (255, 245, 250), 0.55),
        False,
        [transform(p) for p in left]
    )

    pygame.draw.aalines(
        surface,
        mix(base_color, tip_color, 0.65),
        False,
        [transform(p) for p in right]
    )

    # Fine petal veins
    for side in [-1, 1]:
        for vein in range(1, 4):
            points = []

            for i in range(32):
                t = 0.08 + i / 31 * 0.83

                x = (
                    curve * t
                    + side * width * vein / 6
                    * math.sin(math.pi * t)
                )

                y = -length * t

                points.append(
                    transform(Vector(x, y))
                )

            pygame.draw.aalines(
                surface,
                mix(base_color, tip_color, 0.58),
                False,
                points
            )


# -------------------- Golden Centre --------------------

def draw_center(surface, progress, time):
    opening = smooth((progress - 0.45) / 0.55)

    if opening <= 0:
        return

    y = CY - 52

    draw_glow(surface, gold_glow, CX, y)

    for i in range(85):
        angle = i * 2.399963

        radius = (
            math.sqrt(i / 85)
            * 45 * opening
        )

        x = CX + math.cos(angle) * radius
        py = y + math.sin(angle) * radius * 0.45

        brightness = (
            0.5 + 0.5 * math.sin(time * 2 + i)
        )

        color = mix(
            (210, 120, 25),
            (255, 240, 140),
            brightness
        )

        pygame.draw.circle(
            surface,
            color,
            (int(x), int(py)),
            3
        )

        pygame.draw.circle(
            surface,
            (255, 245, 185),
            (int(x - 1), int(py - 1)),
            1
        )


# -------------------- Complete Lotus --------------------

def draw_lotus(surface, progress, time):

    layers = [
        (
            [-65, 65, -48, 48, -30, 30, -15, 15, 0],
            310, 80,
            (75, 12, 90),
            (225, 135, 220),
            0.0
        ),
        (
            [-90, 90, -70, 70, -50, 50, -28, 28, 0],
            275, 88,
            (135, 20, 105),
            (255, 175, 220),
            0.10
        ),
        (
            [-112, 112, -95, 95, -75, 75, -50, 50],
            235, 82,
            (185, 35, 120),
            (255, 205, 230),
            0.20
        )
    ]

    for angles, length, width, base, tip, delay in layers:
        for i, angle in enumerate(angles):

            offset = abs(angle) / 900

            opening = smooth(
                (progress - delay - offset)
                / (1 - delay - offset)
            )

            petal(
                surface,
                angle,
                length - abs(angle) * 0.25,
                width,
                base,
                tip,
                opening,
                time,
                i * 0.6
            )

    draw_center(surface, progress, time)

    front = smooth((progress - 0.30) / 0.70)

    for i, angle in enumerate(
        [-125, 125, -105, 105, -85, 85]
    ):
        petal(
            surface,
            angle,
            180,
            70,
            (200, 45, 125),
            (255, 225, 240),
            front,
            time,
            i
        )

    for i, angle in enumerate([-58, 58, 0]):
        petal(
            surface,
            angle,
            100,
            55,
            (220, 65, 145),
            (255, 235, 245),
            front,
            time,
            i
        )


# -------------------- Water Effects --------------------

def draw_water(surface, time):
    water = pygame.Surface(
        (WIDTH, HEIGHT), pygame.SRCALPHA
    )

    for i in range(13):
        phase = (time * 0.13 + i / 13) % 1

        radius = 40 + phase * 540
        alpha = int(90 * (1 - phase))

        rect = pygame.Rect(
            int(CX - radius),
            int(CY + 35 - radius * 0.13),
            int(radius * 2),
            int(radius * 0.26)
        )

        pygame.draw.ellipse(
            water,
            (145, 125, 220, alpha),
            rect,
            1
        )

    for i in range(40):
        y = CY + 35 + i * 8

        x = 950 + math.sin(time + i) * 15

        width = (
            20 + i * 1.8
        ) * (0.5 + 0.5 * math.sin(time * 2 + i))

        pygame.draw.line(
            water,
            (180, 190, 230, max(0, 65 - i)),
            (int(x - width), y),
            (int(x + width), y),
            2
        )

    surface.blit(water, (0, 0))


def draw_reflection(surface, flower, time):
    reflection = flower.subsurface(
        (0, 0, WIDTH, CY)
    ).copy()

    reflection = pygame.transform.flip(
        reflection, False, True
    )

    reflection = pygame.transform.smoothscale(
        reflection, (WIDTH, 240)
    )

    for y in range(0, 240, 3):
        strip = reflection.subsurface(
            (0, y, WIDTH, 3)
        ).copy()

        offset = int(
            math.sin(y * 0.09 + time * 2)
            * (3 + y * 0.035)
        )

        alpha = int(75 * (1 - y / 240))
        strip.set_alpha(alpha)

        surface.blit(
            strip,
            (offset, CY + 20 + y)
        )


# -------------------- Magical Fireflies --------------------

def draw_fireflies(surface, time):
    for x, y, phase, speed in fireflies:

        px = (
            x + math.sin(time * speed + phase) * 35
        )

        py = (
            y + math.cos(time * speed * 0.7 + phase) * 25
        )

        pulse = (
            0.5 + 0.5 * math.sin(time * 2 + phase)
        )

        if pulse > 0.35:
            draw_glow(
                surface, firefly_glow, px, py
            )

            color = mix(
                (100, 75, 30),
                (255, 235, 160),
                pulse
            )

            pygame.draw.circle(
                surface,
                color,
                (int(px), int(py)),
                2
            )


# -------------------- Typography --------------------

title_font = pygame.font.SysFont(
    "georgia", 40, italic=True
)

small_font = pygame.font.SysFont(
    "georgia", 16
)

title = title_font.render(
    "L O T U S",
    True,
    (235, 210, 230)
)

subtitle = small_font.render(
    "A moment of serenity",
    True,
    (155, 145, 180)
)


# -------------------- Main Animation --------------------

start = pygame.time.get_ticks()
running = True
fullscreen = False

while running:
    clock.tick(60)

    time = (
        pygame.time.get_ticks() - start
    ) / 1000

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_SPACE:
                start = pygame.time.get_ticks()

            elif event.key == pygame.K_f:
                fullscreen = not fullscreen

                flags = (
                    pygame.FULLSCREEN | pygame.SCALED
                    if fullscreen else 0
                )

                screen = pygame.display.set_mode(
                    (WIDTH, HEIGHT), flags
                )

            elif event.key == pygame.K_s:
                pygame.image.save(
                    screen, "beautiful_lotus.png"
                )

    progress = smooth(time / BLOOM_DURATION)

    screen.blit(background, (0, 0))

    draw_sky(screen, time)

    draw_glow(
        screen, pink_glow, CX, CY - 100
    )

    draw_water(screen, time)

    # Floating lotus leaves
    draw_leaf(
        screen,
        CX - 240,
        CY + 65 + math.sin(time) * 3,
        180, 47, -8
    )

    draw_leaf(
        screen,
        CX + 250,
        CY + 85 + math.cos(time) * 3,
        195, 50, 9
    )

    draw_leaf(
        screen,
        CX - 100,
        CY + 125,
        125, 32, -5
    )

    flower = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    draw_lotus(flower, progress, time)

    draw_reflection(screen, flower, time)

    screen.blit(flower, (0, 0))

    draw_fireflies(screen, time)

    screen.blit(
        title,
        (CX - title.get_width() // 2, 45)
    )

    screen.blit(
        subtitle,
        (CX - subtitle.get_width() // 2, 105)
    )

    pygame.display.flip()

pygame.quit()
