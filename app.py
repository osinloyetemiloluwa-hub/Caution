"""
Caution API - Similar to PopCat's caution endpoint
Generates caution/warning sign images with custom text overlay
"""

from flask import Flask, request, send_file
from PIL import Image, ImageDraw, ImageFont
import io
import textwrap
import math

app = Flask(__name__)

# Try to load a better font, fall back to default if not available
try:
    # Try common system fonts
    DEFAULT_FONT_SIZE = 60
    try:
        FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        FONT = ImageFont.truetype(FONT_PATH, DEFAULT_FONT_SIZE)
    except:
        try:
            FONT_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
            FONT = ImageFont.truetype(FONT_PATH, DEFAULT_FONT_SIZE)
        except:
            FONT_PATH = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
            FONT = ImageFont.truetype(FONT_PATH, DEFAULT_FONT_SIZE)
except:
    FONT = ImageFont.load_default()
    DEFAULT_FONT_SIZE = 20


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

    # Draw exclamation mark
    draw.text((exclamation_x, exclamation_y), '!', font=ImageFont.truetype(FONT_PATH, 120),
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


@app.route('/v2/caution')
def caution():
    """
    Caution API endpoint
    GET /v2/caution?text=YourTextHere

    Returns:
        PNG image with caution sign and text overlay
    """
    text = request.args.get('text', 'CAUTION')

    # Limit text length
    if len(text) > 100:
        text = text[:100]

    # Generate image
    img = create_caution_image(text)

    # Save to bytes buffer
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype='image/png',
        as_attachment=False,
        download_name='caution.png'
    )


@app.route('/health')
def health():
    """Health check endpoint"""
    return {'status': 'ok', 'message': 'Caution API is running'}


@app.route('/')
def index():
    """API documentation"""
    return '''
    <html>
    <head><title>Caution API</title></head>
    <body>
    <h1>Caution API</h1>
    <p>A simple API to generate caution sign images with custom text.</p>
    <h2>Usage</h2>
    <p><code>/v2/caution?text=YourTextHere</code></p>
    <h2>Example</h2>
    <p><img src="/v2/caution?text=BE+CAREFUL" alt="Caution Example" /></p>
    </body>
    </html>
    '''


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
