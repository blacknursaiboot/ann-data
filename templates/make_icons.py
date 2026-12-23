from PIL import Image, ImageDraw, ImageFont

def make_icon(size, path):
    img = Image.new('RGB', (size, size), color='#1a73e8')  # blue background
    draw = ImageDraw.Draw(img)

    # Draw a white "A" in the center
    try:
        font = ImageFont.truetype("arial.ttf", int(size * 0.6))
    except:
        font = ImageFont.load_default()

    text = "A"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (size - text_w) / 2
    y = (size - text_h) / 2 - bbox[1]

    draw.text((x, y), text, fill='white', font=font)
    img.save(path)

make_icon(192, 'static/icons/icon-192.png')
make_icon(512, 'static/icons/icon-512.png')
print("Icons created")