import random
import math


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return r, g, b


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02X}{g:02X}{b:02X}"


def rgb_to_lab(r: int, g: int, b: int) -> tuple[float, float, float]:
    """Convert RGB to CIE Lab color space."""
    # Normalize to 0-1
    r_, g_, b_ = r / 255.0, g / 255.0, b / 255.0

    # Linearize (sRGB to linear)
    def linearize(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r_lin = linearize(r_)
    g_lin = linearize(g_)
    b_lin = linearize(b_)

    # RGB to XYZ (D65 illuminant)
    x = r_lin * 0.4124564 + g_lin * 0.3575761 + b_lin * 0.1804375
    y = r_lin * 0.2126729 + g_lin * 0.7151522 + b_lin * 0.0721750
    z = r_lin * 0.0193339 + g_lin * 0.1191920 + b_lin * 0.9503041

    # Normalize by D65 white point
    x /= 0.95047
    y /= 1.00000
    z /= 1.08883

    # XYZ to Lab
    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116

    L = 116 * f(y) - 16
    a = 500 * (f(x) - f(y))
    b_val = 200 * (f(y) - f(z))

    return L, a, b_val


def delta_e(hex1: str, hex2: str) -> float:
    """Calculate CIE76 Delta E between two hex colors."""
    r1, g1, b1 = hex_to_rgb(hex1)
    r2, g2, b2 = hex_to_rgb(hex2)
    L1, a1, b1_ = rgb_to_lab(r1, g1, b1)
    L2, a2, b2_ = rgb_to_lab(r2, g2, b2)
    return math.sqrt((L2 - L1) ** 2 + (a2 - a1) ** 2 + (b2_ - b1_) ** 2)


def score_from_delta_e(de: float) -> tuple[str, int, str]:
    """Return (grade, points, grade_color) from a Delta E value."""
    if de <= 2:
        return "PERFECT", 1000, "#FFD700"
    elif de <= 5:
        return "GREAT", 750, "#00E676"
    elif de <= 10:
        return "CLOSE", 500, "#29B6F6"
    elif de <= 20:
        return "OFF", 250, "#FFA726"
    else:
        return "MISS", 0, "#EF5350"


def random_hex(level: int = 1) -> str:
    """Generate a random hex color. Higher levels avoid 'easy' colors."""
    if level <= 2:
        # Any color
        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)
    elif level <= 4:
        # Avoid very dark or very light (harder to match)
        r = random.randint(30, 225)
        g = random.randint(30, 225)
        b = random.randint(30, 225)
    else:
        # Mid-range complex colors
        r = random.randint(50, 200)
        g = random.randint(50, 200)
        b = random.randint(50, 200)
        # Slightly desaturate for extra difficulty
        avg = (r + g + b) // 3
        r = int(r * 0.7 + avg * 0.3)
        g = int(g * 0.7 + avg * 0.3)
        b = int(b * 0.7 + avg * 0.3)

    return rgb_to_hex(r, g, b)
