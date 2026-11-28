"""Create a 1280x720 YouTube thumbnail from a rendered episode frame."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--tag", default="DIMAS")
    args = parser.parse_args()

    source = Image.open(args.image).convert("RGB")
    width, height = 1280, 720
    scale = max(width / source.width, height / source.height)
    resized = source.resize((int(source.width * scale), int(source.height * scale)), Image.Resampling.LANCZOS)
    left = (resized.width - width) // 2
    top = (resized.height - height) // 2
    background = resized.crop((left, top, left + width, top + height)).filter(ImageFilter.GaussianBlur(8))
    background = Image.blend(background, Image.new("RGB", (width, height), (10, 12, 18)), 0.48)
    foreground = source.copy()
    fg_scale = min(650 / foreground.width, 620 / foreground.height)
    foreground = foreground.resize((int(foreground.width * fg_scale), int(foreground.height * fg_scale)), Image.Resampling.LANCZOS)
    x = width - foreground.width - 36
    y = (height - foreground.height) // 2
    background.paste(foreground, (x, y))
    draw = ImageDraw.Draw(background, "RGBA")
    draw.rounded_rectangle((42, 38, 360, 100), radius=20, fill=(245, 174, 45, 240))
    bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    regular_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try:
        tag_font = ImageFont.truetype(bold_path, 28)
        title_font = ImageFont.truetype(bold_path, 66)
    except OSError:
        tag_font = ImageFont.load_default()
        title_font = ImageFont.load_default()
    draw.text((66, 54), args.tag.upper(), font=tag_font, fill=(20, 20, 24, 255))
    # Break long titles into short lines while keeping text in the left safe zone.
    words = args.title.split()
    lines, line = [], ""
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=title_font)[2] > 690 and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    y_text = 155
    for text in lines[:4]:
        draw.text((48, y_text), text, font=title_font, fill=(255, 255, 255, 255),
                  stroke_width=4, stroke_fill=(0, 0, 0, 230))
        y_text += 82
    draw.rounded_rectangle((42, 650, 1238, 682), radius=12, fill=(0, 0, 0, 120))
    background.save(args.output, quality=95)
    print("Thumbnail:", Path(args.output).resolve())


if __name__ == "__main__":
    main()
