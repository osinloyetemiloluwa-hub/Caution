"""Test script to verify the caution image generation works"""
from PIL import Image, ImageDraw, ImageFont
import io
import textwrap

def create_caution_image(text: str) -> Image.Image:
    """
    Create a caution sign image with the given text

    Args:
        text: The text to overlay on the caution sign

    Returns:
        PIL Image object with caution sign and text
    """
    # Image dimensions
    width, height = 512, 512

    # Create base image with yellow background
    img = Image.new('RGB', (width, height), '#FFD700')
    draw = ImageDraw.Draw(img)

    # Draw black triangle border (caution sign style)
    margin = 30
    triangle_points = [
        (width // 2, margin),  # Top center
        (width - margin, height - margin),  # Bottom right
        (margin, height - margin),  # Bottom left
    ]

    # Draw filled triangle
    draw.polygon(triangle_points, fill='#FFD700')

    # Draw triangle border
    draw.polygon(triangle_points, outline='black', width=8)

    # Draw exclamation mark in the triangle
    exclamation_y = height // 2 - 20
    exclamation_x = width // 2

    # Try to load font, use default if not available
    try:
        FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        font = ImageFont.truetype(FONT_PATH, 120)
    except:
        try:
            FONT_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
            font = ImageFont.truetype(FONT_PATH, 120)
        except:
            try:
                FONT_PATH = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
                font = ImageFont.truetype(FONT_PATH, 120)
            except:
                font = ImageFont.load_default()

    # Draw exclamation mark
    draw.text((exclamation_x, exclamation_y), '!', font=font,
              fill='black', anchor='mm')

    # Draw text below the triangle
    # Calculate font size based on text length
    text_length = len(text)
    if text_length <= 5:
        font_size = 50
    elif text_length <= 10:
        font_size = 40
    elif text_length <= 20:
        font_size = 30
    else:
        font_size = 24

    # Load font with calculated size
    try:
        text_font = ImageFont.truetype(FONT_PATH, font_size)
    except:
        text_font = ImageFont.load_default()

    # Wrap text to fit within image width
    max_chars_per_line = 20 if font_size <= 30 else 15
    wrapped_text = textwrap.fill(text, width=max_chars_per_line)

    # Calculate text position
    text_y = height - 120
    lines = wrapped_text.split('\n')

    # Draw text with black background rectangle for better visibility
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=text_font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Position for this line
        x = (width - text_width) // 2
        y = text_y + (i * (text_height + 10))

        # Draw text shadow/outline for better visibility
        for offset_x in [-2, 2]:
            for offset_y in [-2, 2]:
                draw.text((x + offset_x, y + offset_y), line, font=text_font, fill='white')

        # Draw main text
        draw.text((x, y), line, font=text_font, fill='black')

    return img

# Test the function
if __name__ == '__main__':
    print("Testing caution image generation...")
    img = create_caution_image("hiiiiiiii")
    img.save('/workspace/caution-api/test_output.png')
    print("Test image saved to /workspace/caution-api/test_output.png")
    print("Test successful!")
