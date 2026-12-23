import pygame as pg
import random
import math

from math import sin, cos, sqrt, tau, atan2, asin

pg.init()

# ============================================================
#                    WINDOW CONFIGURATION
# ============================================================

WIDTH, HEIGHT = 1200, 800
FPS = 60

screen = pg.display.set_mode((WIDTH, HEIGHT))

pg.display.set_caption(
    "COSMOS — A Journey Through The Solar System"
)

clock = pg.time.Clock()

CX = WIDTH // 2
CY = HEIGHT // 2

CENTER = (CX, CY)

rng = random.Random(17)

TAU = math.tau
PI = math.pi


# ============================================================
#                        TYPOGRAPHY
# ============================================================

title_font = pg.font.SysFont(
    "georgia",
    32
)

planet_font = pg.font.SysFont(
    "consolas",
    15
)

small_font = pg.font.SysFont(
    "consolas",
    14
)

subtitle_font = pg.font.SysFont(
    "georgia",
    15,
    italic=True
)


# ============================================================
#                      HELPER FUNCTIONS
# ============================================================

def clamp(value, minimum=0, maximum=255):

    return max(
        minimum,
        min(maximum, value)
    )


def mix(a, b, t):

    t = clamp(t, 0, 1)

    return tuple(
        int(x + (y - x) * t)
        for x, y in zip(a, b)
    )


def point(x, y):

    return int(x), int(y)


# ============================================================
#                       GLOW GENERATOR
# ============================================================

def create_glow(radius, color, power=3):

    surface = pg.Surface(
        (radius * 2, radius * 2)
    )

    surface.fill((0, 0, 0))

    for r in range(radius, 0, -1):

        intensity = (
            1 - r / radius
        ) ** power

        glow_color = [

            int(channel * intensity)

            for channel in color
        ]

        pg.draw.circle(
            surface,
            glow_color,
            (radius, radius),
            r
        )

    return surface


def draw_glow(surface, glow, position):

    rect = glow.get_rect(
        center=position
    )

    surface.blit(
        glow,
        rect,
        special_flags=pg.BLEND_ADD
    )


# ============================================================
#                       LIGHTING SYSTEM
# ============================================================

sun_halo = create_glow(
    205,
    (255, 115, 25)
)

sun_flare = create_glow(
    95,
    (255, 165, 50)
)

sun_outer_glow = create_glow(
    290,
    (85, 35, 12)
)

star_glow = create_glow(
    12,
    (65, 94, 135)
)

earth_glow = create_glow(
    30,
    (25, 75, 125)
)

neptune_glow = create_glow(
    38,
    (15, 35, 100)
)

jupiter_glow = create_glow(
    65,
    (65, 35, 15)
)


# ============================================================
#                     DEEP SPACE BACKGROUND
# ============================================================

background = pg.Surface(
    (WIDTH, HEIGHT)
)

background.fill(
    (3, 5, 15)
)


# ============================================================
#                      COLOURFUL NEBULAE
# ============================================================

nebula_colors = [

    (6, 8, 19),
    (14, 5, 16),
    (3, 12, 19),
    (10, 5, 22),
    (5, 9, 20)
]

for _ in range(95):

    x = rng.randrange(WIDTH)

    y = int(
        630
        - 0.42 * x
        + rng.gauss(0, 88)
    )

    radius = rng.randrange(45, 170)

    color = rng.choice(
        nebula_colors
    )

    nebula = create_glow(
        radius,
        color
    )

    draw_glow(
        background,
        nebula,
        (x, y)
    )


# ============================================================
#                       MILKY WAY
# ============================================================

for i in range(4500):

    x = rng.randrange(WIDTH)

    if i % 2:

        y = rng.randrange(HEIGHT)

    else:

        y = int(
            630
            - 0.42 * x
            + rng.gauss(0, 85)
        )

    brightness = int(
        30 + 185 * rng.random() ** 4
    )

    color = (

        brightness,
        brightness,
        min(255, brightness + 32)
    )

    background.set_at(
        (x, y),
        color
    )


# ============================================================
#                     TWINKLING STARS
# ============================================================

stars = [

    (
        rng.randrange(WIDTH),
        rng.randrange(HEIGHT),
        rng.random() * TAU,
        rng.uniform(0.5, 1.8)
    )

    for _ in range(75)
]


def draw_stars(time):

    for x, y, phase, speed in stars:

        pulse = (

            0.5
            + 0.5 * sin(time * speed + phase)
        )

        brightness = int(
            90 + 160 * pulse
        )

        draw_glow(
            screen,
            star_glow,
            (x, y)
        )

        color = (

            brightness,
            brightness,
            min(255, brightness + 20)
        )

        length = 1 if pulse < 0.8 else 2

        pg.draw.line(
            screen,
            color,
            (x - length, y),
            (x + length, y)
        )

        pg.draw.line(
            screen,
            color,
            (x, y - length - 1),
            (x, y + length + 1)
        )


# ============================================================
#                       SHOOTING STARS
# ============================================================

def draw_shooting_star(time):

    cycle = time % 12

    if cycle > 1.7:
        return

    progress = cycle / 1.7

    x = 70 + progress * 490
    y = 30 + progress * 185

    visibility = sin(progress * PI)

    for i in range(50):

        t = i / 50

        px = x - i * 2.8
        py = y - i * 1.05

        color = mix(

            (5, 8, 20),
            (225, 235, 255),

            (1 - t) ** 2 * visibility
        )

        pg.draw.circle(
            screen,
            color,
            point(px, py),
            1
        )

    draw_glow(
        screen,
        star_glow,
        point(x, y)
    )


# ============================================================
#                       PLANET DATA
# ============================================================

# Name
# Orbital radius
# Planet radius
# Orbital period in animation seconds
# Starting angle
# Base colour

planets = [

    (
        "Mercury",
        83,
        6,
        10,
        3.60,
        (174, 155, 139)
    ),

    (
        "Venus",
        120,
        11,
        17,
        5.75,
        (250, 181, 94)
    ),

    (
        "Earth",
        164,
        13,
        25,
        1.02,
        (30, 115, 219)
    ),

    (
        "Mars",
        208,
        9,
        34,
        4.53,
        (215, 87, 46)
    ),

    (
        "Jupiter",
        309,
        35,
        62,
        2.85,
        (230, 175, 132)
    ),

    (
        "Saturn",
        395,
        28,
        88,
        -0.48,
        (237, 202, 144)
    ),

    (
        "Uranus",
        473,
        19,
        118,
        1.32,
        (105, 216, 226)
    ),

    (
        "Neptune",
        551,
        18,
        151,
        3.88,
        (54, 104, 240)
    )
]


# ============================================================
#                       ASTEROID BELT
# ============================================================

asteroids = [

    (
        rng.uniform(235, 266),
        rng.random() * TAU,
        rng.randrange(55, 145)
    )

    for _ in range(650)
]


# ============================================================
#                    ORBITAL MATHEMATICS
# ============================================================

tilt = 0.59


def orbit(distance, angle):

    x = CX + distance * cos(angle)

    y = CY + distance * tilt * sin(angle)

    return round(x), round(y)


# ============================================================
#                      ORBITAL PATHS
# ============================================================

orbit_surface = pg.Surface(
    (WIDTH, HEIGHT),
    pg.SRCALPHA
)

for name, distance, radius, period, start, color in planets:

    points = [

        orbit(
            distance,
            i * TAU / 360
        )

        for i in range(360)
    ]

    pg.draw.aalines(
        orbit_surface,
        (65, 82, 115, 135),
        True,
        points
    )


def draw_asteroid_belt(time):

    for distance, angle, brightness in asteroids:

        speed = (
            0.12 * (250 / distance) ** 1.5
        )

        position = orbit(
            distance,
            angle + time * speed
        )

        color = (

            brightness,
            brightness,
            int(brightness * 0.9)
        )

        screen.set_at(
            position,
            color
        )


# ============================================================
#                PROCEDURAL PLANET GENERATOR
# ============================================================

def create_planet(
        name,
        radius,
        base_color,
        angle,
        spin
):

    diameter = radius * 2 + 1

    image = pg.Surface(
        (diameter, diameter),
        pg.SRCALPHA
    )

    for j in range(-radius, radius + 1):

        y = j / radius

        for i in range(-radius, radius + 1):

            x = i / radius

            distance = x * x + y * y

            if distance > 1:
                continue

            # Reconstruct a spherical surface

            z = sqrt(
                max(0, 1 - distance)
            )

            # Longitude and latitude

            u = atan2(x, z) + spin

            v = asin(y)

            # Procedural surface texture

            noise = (

                sin(6 * u + 3 * sin(5 * v))

                + sin(9 * v + 2 * cos(4 * u))

                + 0.5 * sin(17 * u + 11 * v)
            )

            color = base_color

            brightness = 1 + 0.07 * noise

            # =================================================
            # SUN
            # =================================================

            if name == "Sun":

                brightness = (

                    0.94

                    + 0.10 * noise

                    + 0.07 * sin(
                        38 * v + 5 * noise
                    )
                )

                color = (

                    255,

                    185 + 32 * z,

                    75 + 53 * z
                )

            # =================================================
            # MERCURY
            # =================================================

            elif name == "Mercury":

                brightness = (

                    0.92
                    + 0.13 * noise
                )

                if noise > 1.3:

                    color = (
                        120, 110, 105
                    )

            # =================================================
            # EARTH
            # =================================================

            elif name == "Earth":

                # Ocean

                color = (
                    25, 105, 215
                )

                # Continents

                if noise > 0.55:

                    color = (
                        78, 163, 108
                    )

                # Desert regions

                if noise > 1.65:

                    color = (
                        186, 169, 105
                    )

                # Cloud formations

                clouds = (

                    sin(23 * v + 3 * noise)

                    + cos(8 * u + v)
                )

                if clouds > 1.46:

                    color = (
                        222, 241, 255
                    )

                # Polar ice caps

                if abs(y) > 0.88:

                    color = (
                        235, 248, 255
                    )

            # =================================================
            # MARS
            # =================================================

            elif name == "Mars":

                color = (
                    215, 87, 46
                )

                if noise > 0.9:

                    color = (
                        165, 61, 35
                    )

                if noise < -1.1:

                    color = (
                        236, 136, 79
                    )

                if abs(y) > 0.93:

                    color = (
                        235, 210, 185
                    )

            # =================================================
            # VENUS, JUPITER AND SATURN
            # =================================================

            elif name in (
                "Jupiter",
                "Saturn",
                "Venus"
            ):

                w = v + 0.023 * noise

                brightness = (

                    1

                    + 0.16 * sin(21 * w)

                    + 0.08 * cos(47 * w)
                )

                # Jupiter's Great Red Spot

                if name == "Jupiter":

                    spot = (

                        (
                            sin((u - 0.46) / 2)
                            * 2 / 0.32
                        ) ** 2

                        + (
                            (y - 0.32) / 0.115
                        ) ** 2
                    )

                    if spot < 1:

                        color = (
                            202, 91, 55
                        )

            # =================================================
            # URANUS
            # =================================================

            elif name == "Uranus":

                brightness = (

                    1
                    + 0.035 * sin(12 * v)
                    + 0.025 * noise
                )

            # =================================================
            # NEPTUNE
            # =================================================

            elif name == "Neptune":

                brightness = (

                    1
                    + 0.08 * sin(20 * v + noise)
                )

                if noise > 1.7:

                    color = (
                        42, 70, 175
                    )

            # =================================================
            # DYNAMIC SUNLIGHT
            # =================================================

            if name != "Sun":

                light = max(

                    0,

                    -x * cos(angle)

                    - y * sin(angle) * 0.8

                    + z * 0.46
                )

                brightness *= (

                    0.19 + 0.85 * light
                )

            # Atmospheric rim lighting

            rim = (1 - z) ** 3

            final_color = [

                int(
                    clamp(
                        channel * brightness
                        + rim * 47
                    )
                )

                for channel in color
            ]

            image.set_at(

                (i + radius, j + radius),

                final_color
            )

    return image


# ============================================================
#                       SATURN'S RINGS
# ============================================================

def draw_saturn_rings(position, front):

    px, py = position

    for radius in range(36, 64):

        # Cassini-like division

        if 51 <= radius <= 53:
            continue

        brightness = int(

            142

            + 31 * sin(radius * 2)

            + 23 * cos(radius * 0.43)
        )

        color = (

            brightness,

            int(brightness * 0.87),

            int(brightness * 0.68)
        )

        points = []

        for i in range(81):

            angle = i * TAU / 160

            x = radius * cos(angle)

            y = (

                radius
                * 0.27
                * sin(angle)
                * (1 if front else -1)
            )

            # Tilted ring system

            rx = (

                px
                + x * 0.96
                + y * 0.28
            )

            ry = (

                py
                - x * 0.28
                + y * 0.96
            )

            points.append(
                (rx, ry)
            )

        pg.draw.aalines(

            screen,
            color,
            False,
            points
        )


# ============================================================
#                      SOLAR CORONA
# ============================================================

def draw_solar_corona(time):

    for i in range(95):

        angle = (
            i * TAU / 95
            + time * 0.035
        )

        pulse = (

            0.5
            + 0.5 * sin(time * 2 + i * 3.7)
        )

        inner = 45

        outer = (

            48
            + 6 * pulse
            + 3 * sin(i * 2.6)
        )

        start = (

            CX + inner * cos(angle),

            CY + inner * sin(angle)
        )

        end = (

            CX + outer * cos(angle),

            CY + outer * sin(angle)
        )

        color = mix(

            (160, 65, 15),

            (255, 190, 65),

            pulse
        )

        pg.draw.aaline(
            screen,
            color,
            start,
            end
        )


# ============================================================
#                    EARTH'S MOON
# ============================================================

def draw_moon(position, time):

    angle = time * 1.7

    x = (

        position[0]
        + 23 * cos(angle)
    )

    y = (

        position[1]
        + 16 * sin(angle)
    )

    pg.draw.circle(

        screen,

        (115, 125, 145),

        point(x, y),

        4
    )

    pg.draw.circle(

        screen,

        (210, 216, 225),

        point(x - 1, y - 1),

        3
    )

    pg.draw.circle(

        screen,

        (145, 155, 170),

        point(x, y),

        1
    )


# ============================================================
#                    PLANET LABELS
# ============================================================

planet_labels = {}

for name, *_ in planets:

    planet_labels[name] = planet_font.render(

        name.upper(),

        True,

        (202, 218, 238)
    )


def draw_planet_label(name, position, radius):

    text = planet_labels[name]

    x, y = position

    if name == "Mercury":

        direction = -1 if x < CX else 1

        rect = text.get_rect(

            center=(

                x + direction * 42,

                y + 15
            )
        )

    elif name == "Saturn":

        rect = text.get_rect(

            midtop=(

                x,

                y + radius + 10
            )
        )

    else:

        rect = text.get_rect(

            midtop=(

                x,

                y + radius + 7
            )
        )

    screen.blit(
        text,
        rect
    )


# ============================================================
#                     SOLAR SYSTEM
# ============================================================

def draw_solar_system(time, show_labels):

    scene = [

        (
            0,
            "Sun",
            46,
            (255, 190, 75),
            0,
            CENTER
        )
    ]

    for planet in planets:

        name, distance, radius, period, start, color = planet

        angle = (

            start
            + time * TAU / period
        )

        position = orbit(
            distance,
            angle
        )

        depth = (

            distance * sin(angle)
        )

        scene.append(

            (
                depth,
                name,
                radius,
                color,
                angle,
                position
            )
        )

    # Draw distant planets first

    scene.sort(
        key=lambda item: item[0]
    )

    for depth, name, radius, color, angle, position in scene:

        # Sun lighting

        if name == "Sun":

            draw_glow(
                screen,
                sun_outer_glow,
                position
            )

            draw_glow(
                screen,
                sun_halo,
                position
            )

            draw_glow(
                screen,
                sun_flare,
                position
            )

            draw_solar_corona(time)

        # Atmospheric glows

        if name == "Earth":

            draw_glow(
                screen,
                earth_glow,
                position
            )

            draw_moon(
                position,
                time
            )

        elif name == "Neptune":

            draw_glow(
                screen,
                neptune_glow,
                position
            )

        elif name == "Jupiter":

            draw_glow(
                screen,
                jupiter_glow,
                position
            )

        # Back half of Saturn's rings

        if name == "Saturn":

            draw_saturn_rings(
                position,
                False
            )

        # Individual rotation speeds

        rotation_speeds = {

            "Sun": 0.16,
            "Mercury": 0.10,
            "Venus": -0.08,
            "Earth": 0.48,
            "Mars": 0.42,
            "Jupiter": 0.65,
            "Saturn": 0.51,
            "Uranus": -0.30,
            "Neptune": 0.35
        }

        spin = (

            time * rotation_speeds[name]
        )

        image = create_planet(

            name,
            radius,
            color,
            angle,
            spin
        )

        rect = image.get_rect(
            center=position
        )

        screen.blit(
            image,
            rect
        )

        # Front half of Saturn's rings

        if name == "Saturn":

            draw_saturn_rings(
                position,
                True
            )

        # Planet names

        if show_labels and name != "Sun":

            draw_planet_label(

                name,
                position,
                radius
            )


# ============================================================
#                     USER INTERFACE
# ============================================================

title = title_font.render(

    "C O S M O S",

    True,

    (245, 235, 212)
)

subtitle = subtitle_font.render(

    "A journey through the solar system",

    True,

    (145, 165, 200)
)


def draw_interface(speed, paused):

    screen.blit(
        title,
        (30, 24)
    )

    screen.blit(
        subtitle,
        (32, 67)
    )

    pg.draw.aaline(

        screen,

        (65, 85, 115),

        (32, 96),

        (235, 96)
    )

    status = (

        "PAUSED"

        if paused

        else f"{speed:g}x"
    )

    speed_text = small_font.render(

        f"ORBITAL SPEED  /  {status}",

        True,

        (135, 175, 210)
    )

    screen.blit(

        speed_text,

        (32, 110)
    )

    footer = small_font.render(

        "08 PLANETS    /    01 STAR    /    SOLAR SYSTEM",

        True,

        (100, 125, 160)
    )

    screen.blit(

        footer,

        (

            CX - footer.get_width() // 2,

            HEIGHT - 30
        )
    )


# ============================================================
#                       MAIN ANIMATION
# ============================================================

running = True

paused = False
fullscreen = False

show_labels = True
show_orbits = True

time = 0.0

speed = 1.0


while running:

    dt = min(
        0.06,
        clock.tick(FPS) / 1000
    )

    # --------------------------------------------------------
    # EVENT HANDLING
    # --------------------------------------------------------

    for event in pg.event.get():

        if event.type == pg.QUIT:

            running = False

        elif event.type == pg.KEYDOWN:

            # Exit

            if event.key == pg.K_ESCAPE:

                running = False

            # Pause

            elif event.key == pg.K_SPACE:

                paused = not paused

            # Toggle labels

            elif event.key == pg.K_l:

                show_labels = not show_labels

            # Toggle orbital paths

            elif event.key == pg.K_o:

                show_orbits = not show_orbits

            # Increase orbital speed

            elif event.key == pg.K_UP:

                speed = min(
                    16,
                    speed * 2
                )

            # Decrease orbital speed

            elif event.key == pg.K_DOWN:

                speed = max(
                    0.125,
                    speed / 2
                )

            # Reset simulation

            elif event.key == pg.K_r:

                time = 0.0
                speed = 1.0

            # Save screenshot

            elif event.key == pg.K_s:

                pg.image.save(

                    screen,

                    "solar_system.png"
                )

                print(
                    "Screenshot saved!"
                )

            # Fullscreen

            elif event.key == pg.K_f:

                fullscreen = not fullscreen

                flags = (

                    pg.FULLSCREEN | pg.SCALED

                    if fullscreen

                    else 0
                )

                screen = pg.display.set_mode(

                    (WIDTH, HEIGHT),

                    flags
                )

    # --------------------------------------------------------
    # UPDATE TIME
    # --------------------------------------------------------

    if not paused:

        time += dt * speed

    # --------------------------------------------------------
    # DRAW BACKGROUND
    # --------------------------------------------------------

    screen.blit(

        background,

        (0, 0)
    )

    draw_stars(time)

    draw_shooting_star(time)

    # --------------------------------------------------------
    # DRAW ORBITAL PATHS
    # --------------------------------------------------------

    if show_orbits:

        screen.blit(

            orbit_surface,

            (0, 0)
        )

    # --------------------------------------------------------
    # DRAW ASTEROID BELT
    # --------------------------------------------------------

    draw_asteroid_belt(time)

    # --------------------------------------------------------
    # DRAW ALL PLANETS
    # --------------------------------------------------------

    draw_solar_system(

        time,

        show_labels
    )

    # --------------------------------------------------------
    # DRAW INTERFACE
    # --------------------------------------------------------

    if show_labels:

        draw_interface(

            speed,

            paused
        )

    # --------------------------------------------------------
    # UPDATE DISPLAY
    # --------------------------------------------------------

    pg.display.flip()


pg.quit()