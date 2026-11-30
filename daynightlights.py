# Day/night cycle: moonlight through trees -> sunrise -> day -> sunset -> moonlight
import board
import neopixel
import time
import math

PIXEL_PIN = board.A1
NUM_PIXELS = 9
MASTER = 0.75          # overall brightness (0.0 - 1.0)

# ---- Day cycle timing -------------------------------------------------------
#CYCLE_SECONDS = 24 * 60 * 60   # one full night->day->night cycle. Try 120 to preview.
CYCLE_SECONDS = 200.0
START_AT = 0.0                 # where in the cycle to start at power-up (0.0 = midnight, 0.5 = noon)

# ---- "Light through leaves" motion -----------------------------------------
WAVE_PERIOD = 2.0      # seconds for the main brightness wave to drift past
WAVE_SPREAD = 1.0      # how many wave crests fit across the strip
SHIMMER_PERIOD = 7.0  # slower second wave, so the pattern never looks mechanical
SHIMMER_AMOUNT = 0.8   # how much the shimmer dims things (0 = off)

# ---- Color keyframes --------------------------------------------------------
# (position in cycle 0.0-1.0, shadow color, highlight color)
# Each pixel drifts between its phase's shadow and highlight color.
# Repeating a keyframe makes that phase hold steady for a while.
NIGHT_DARK, NIGHT_LIGHT = (0, 0, 12), (30, 60, 140)
DAWN_DARK, DAWN_LIGHT = (40, 5, 0), (255, 100, 10)
DAY_DARK, DAY_LIGHT = (90, 60, 5), (255, 210, 70)
DUSK_DARK, DUSK_LIGHT = (50, 0, 0), (255, 30, 0)

KEYFRAMES = [
    (0.00, NIGHT_DARK, NIGHT_LIGHT),  # midnight
    (0.20, NIGHT_DARK, NIGHT_LIGHT),  # ~5am, still night
    (0.25, DAWN_DARK, DAWN_LIGHT),    # ~6am sunrise
    (0.32, DAY_DARK, DAY_LIGHT),      # ~8am full day
    (0.68, DAY_DARK, DAY_LIGHT),      # ~4pm still day
    (0.75, DUSK_DARK, DUSK_LIGHT),    # ~6pm sunset
    (0.82, NIGHT_DARK, NIGHT_LIGHT),  # ~8pm moonlight
    (1.00, NIGHT_DARK, NIGHT_LIGHT),  # back to midnight (must match first)
]

# -----------------------------------------------------------------------------
pixels = neopixel.NeoPixel(PIXEL_PIN, NUM_PIXELS, brightness=1.0, auto_write=False)

NS = 1000000000
CYCLE_NS = int(CYCLE_SECONDS * NS)
WAVE_NS = int(WAVE_PERIOD * NS)
SHIMMER_NS = int(SHIMMER_PERIOD * NS)


def lerp(c1, c2, t):
    return (c1[0] + (c2[0] - c1[0]) * t,
            c1[1] + (c2[1] - c1[1]) * t,
            c1[2] + (c2[2] - c1[2]) * t)


def smooth(t):
    # ease in/out so phase transitions don't start or stop abruptly
    return t * t * (3 - 2 * t)


def palette_at(pos):
    """Return (shadow, highlight) colors for a cycle position 0.0-1.0."""
    for k in range(len(KEYFRAMES) - 1):
        p0, d0, l0 = KEYFRAMES[k]
        p1, d1, l1 = KEYFRAMES[k + 1]
        if p0 <= pos <= p1:
            t = 0.0 if p1 == p0 else smooth((pos - p0) / (p1 - p0))
            return lerp(d0, d1, t), lerp(l0, l1, t)
    return KEYFRAMES[0][1], KEYFRAMES[0][2]


# Per-pixel offsets along the strip
wave_offsets = [WAVE_SPREAD * i / NUM_PIXELS for i in range(NUM_PIXELS)]
shimmer_offsets = [0.37 * i for i in range(NUM_PIXELS)]  # irregular spacing

start_ns = time.monotonic_ns()
print("Running")

while True:
    now_ns = time.monotonic_ns() - start_ns

    # Work in integer nanoseconds and wrap before converting to float, so the
    # timing stays accurate even after the board has run for weeks.
    pos = ((now_ns % CYCLE_NS) / CYCLE_NS + START_AT) % 1.0
    wave_phase = (now_ns % WAVE_NS) / WAVE_NS
    shimmer_phase = (now_ns % SHIMMER_NS) / SHIMMER_NS

    shadow, highlight = palette_at(pos)

    for i in range(NUM_PIXELS):
        t = math.sin(math.pi * (wave_phase + wave_offsets[i])) ** 2
        shimmer = 1.0 - SHIMMER_AMOUNT * math.sin(math.pi * (shimmer_phase + shimmer_offsets[i])) ** 2
        r, g, b = lerp(shadow, highlight, t)
        k = MASTER * shimmer
        pixels[i] = (int(r * k), int(g * k), int(b * k))
    pixels.show()
