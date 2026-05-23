import os
import base64
import random
from io import BytesIO

# Difficulty-based prompt themes
LEVEL_THEMES = {
    1: [
        "a simple flat colored background with a single solid geometric shape",
        "a plain colored wall with soft even lighting",
        "a minimal abstract painting with large blocks of solid color",
    ],
    2: [
        "a close-up of a colored fabric with subtle texture",
        "a smoothly lit colored ceramic bowl on a white table",
        "a field of flowers with a dominant single color palette",
    ],
    3: [
        "a colorful street market scene with vibrant stalls",
        "an artistic still life with fruits and colored objects",
        "a sunset landscape with a dominant warm color tone",
    ],
    4: [
        "a complex macro photo of colorful butterfly wings",
        "a vibrant underwater coral reef scene",
        "a neon-lit city street at night with reflections",
    ],
    5: [
        "a richly detailed oil painting with complex mixed colors",
        "a kaleidoscopic abstract art piece with intricate color blending",
        "a dense forest with dappled light and complex green-brown tones",
    ],
}


def generate_image(hex_color: str, level: int = 1) -> str | None:
    """
    Generate an image using Gemini Imagen 3 that prominently features the given color.
    Returns base64-encoded PNG string, or None on failure.
    """
    try:
        import google.generativeai as genai

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not set in environment")

        genai.configure(api_key=api_key)

        themes = LEVEL_THEMES.get(level, LEVEL_THEMES[1])
        theme = random.choice(themes)

        prompt = (
            f"A photorealistic image of {theme}. "
            f"The dominant color in the image should closely match the hex color {hex_color}. "
            f"High quality, well-lit, vivid colors."
        )

        # Use Imagen 3 via the generate_images API
        model = genai.ImageGenerationModel("imagen-3.0-generate-002")
        result = model.generate_images(
            prompt=prompt,
            number_of_images=1,
            aspect_ratio="1:1",
        )

        if result.images:
            img_bytes = result.images[0]._image_bytes
            return base64.b64encode(img_bytes).decode("utf-8")

    except Exception as e:
        print(f"[image_gen] Gemini error: {e}")

    # Fallback: generate a colored gradient image using Pillow
    return _fallback_image(hex_color)


def _fallback_image(hex_color: str) -> str:
    """Generate a simple gradient image as fallback."""
    try:
        from PIL import Image, ImageDraw
        import math

        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)

        size = 512
        img = Image.new("RGB", (size, size))
        draw = ImageDraw.Draw(img)

        # Draw a gradient from the color to a slightly varied version
        for y in range(size):
            for x in range(size):
                factor = (math.sin(x / 80) * math.cos(y / 80) + 1) / 2
                nr = min(255, int(r * (0.75 + 0.25 * factor)))
                ng = min(255, int(g * (0.75 + 0.25 * factor)))
                nb = min(255, int(b * (0.75 + 0.25 * factor)))
                draw.point((x, y), fill=(nr, ng, nb))

        buffer = BytesIO()
        img.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    except Exception as e:
        print(f"[image_gen] Fallback image error: {e}")
        return ""
