
import cv2
import pygame
import numpy as np
import random
import math
import sys

# ==========================================
# MELTING SOUL - HOLOGRAM HUMAN
# ==========================================

pygame.init()

WIDTH = 960
HEIGHT = 720

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("MELTING SOUL - HOLOGRAM HUMAN")

clock = pygame.time.Clock()

font = pygame.font.SysFont("consolas", 22)
small_font = pygame.font.SysFont("consolas", 15)

BLACK = (0, 0, 0)
WHITE = (235, 245, 255)
BLUE_WHITE = (180, 210, 255)

# ==========================================
# CAMERA
# ==========================================

cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print("ERROR: Cannot open webcam!")
    pygame.quit()
    sys.exit()

# ==========================================
# BACKGROUND REMOVAL
# ==========================================

background = cv2.createBackgroundSubtractorMOG2(
    history=1000,
    varThreshold=25,
    detectShadows=False
)

calibration_frames = 90
frame_count = 0
calibrated = False

# ==========================================
# VISUAL EFFECT SETTINGS
# ==========================================

DOT_SPACING = 6

glow_layer = pygame.Surface(
    (WIDTH, HEIGHT),
    pygame.SRCALPHA
)

particles = []

time_value = 0

# ==========================================
# PARTICLES
# ==========================================

def create_sparks(mask):
    points = []

    for y in range(0, mask.shape[0], 12):
        for x in range(0, mask.shape[1], 12):
            if mask[y, x] > 0:
                if random.random() < 0.025:
                    points.append((x, y))

    for x, y in points:
        particles.append({
            "x": x,
            "y": y,
            "vx": random.uniform(-1.5, 1.5),
            "vy": random.uniform(-2.0, 0.5),
            "life": random.randint(20, 55)
        })


def update_sparks():
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1

        if p["life"] <= 0:
            particles.remove(p)


def draw_sparks():
    for p in particles:
        x = int(p["x"] * WIDTH / 640)
        y = int(p["y"] * HEIGHT / 480)

        brightness = min(255, p["life"] * 6)

        pygame.draw.circle(
            glow_layer,
            (180, 215, 255, brightness),
            (x, y),
            2
        )


# ==========================================
# HOLOGRAM RENDERING
# ==========================================

def draw_hologram(frame, mask, t):

    screen.fill(BLACK)
    glow_layer.fill((0, 0, 0, 0))

    # Resize mask to display size
    mask = cv2.resize(mask, (WIDTH, HEIGHT))

    # Find foreground points
    ys, xs = np.where(
        mask[::DOT_SPACING, ::DOT_SPACING] > 0
    )

    ys = ys * DOT_SPACING
    xs = xs * DOT_SPACING

    for x, y in zip(xs, ys):

        # Gentle movement
        wave = math.sin(y * 0.025 + t * 2) * 1.5

        px = int(x + wave)
        py = int(y)

        # Random light variation
        flicker = random.random()

        if flicker > 0.97:
            color = (255, 255, 255)
            radius = 3
        elif flicker > 0.65:
            color = (190, 220, 255)
            radius = 2
        else:
            color = (100, 140, 180)
            radius = 1

        # Glow
        pygame.draw.circle(
            glow_layer,
            (120, 170, 255, 22),
            (px, py),
            7
        )

        # Main light point
        pygame.draw.circle(
            screen,
            color,
            (px, py),
            radius
        )

    # Draw glow on top
    screen.blit(glow_layer, (0, 0))

    # Sparks
    draw_sparks()

    screen.blit(glow_layer, (0, 0))


# ==========================================
# MAIN LOOP
# ==========================================

running = True
start_time = pygame.time.get_ticks()

print("MELTING SOUL HOLOGRAM STARTED!")
print("Stay outside the camera view during calibration.")
print("Press C to recalibrate.")
print("Press Q to quit.")

while running:

    clock.tick(30)

    t = (pygame.time.get_ticks() - start_time) / 1000

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key in (pygame.K_q, pygame.K_ESCAPE):
                running = False

            if event.key == pygame.K_c:
                background = cv2.createBackgroundSubtractorMOG2(
                    history=1000,
                    varThreshold=25,
                    detectShadows=False
                )
                frame_count = 0
                calibrated = False

    ret, frame = cap.read()

    if not ret:
        continue

    # Mirror camera
    frame = cv2.flip(frame, 1)

    # Background calibration
    if not calibrated:

        background.apply(frame, learningRate=0.05)
        frame_count += 1

        screen.fill(BLACK)

        title = font.render(
            "CALIBRATING BACKGROUND...",
            True,
            WHITE
        )

        instruction = small_font.render(
            "Please stay outside the camera view",
            True,
            BLUE_WHITE
        )

        progress = int(
            WIDTH * frame_count / calibration_frames
        )

        pygame.draw.rect(
            screen,
            (35, 35, 55),
            (100, 400, WIDTH - 200, 8)
        )

        pygame.draw.rect(
            screen,
            (180, 210, 255),
            (100, 400, progress - 200, 8)
        )

        screen.blit(
            title,
            (WIDTH // 2 - title.get_width() // 2, 300)
        )

        screen.blit(
            instruction,
            (WIDTH // 2 - instruction.get_width() // 2, 350)
        )

        if frame_count >= calibration_frames:
            calibrated = True

        pygame.display.flip()
        continue

    # Detect person
    mask = background.apply(frame, learningRate=0.0001)

    # Clean noise
    kernel = np.ones((3, 3), np.uint8)

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        kernel
    )

    # Create hologram
    draw_hologram(frame, mask, t)

    # Create floating sparks
    if random.random() < 0.6:
        create_sparks(mask)

    update_sparks()

    # Title
    label = small_font.render(
        "MELTING SOUL  |  HOLOGRAM MODE",
        True,
        (100, 130, 170)
    )

    screen.blit(label, (20, 20))

    pygame.display.flip()

# ==========================================
# EXIT
# ==========================================

cap.release()
pygame.quit()
sys.exit()
