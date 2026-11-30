"""
Generate ASCII artwork for my Github profile.
"""

from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "assets" / "artwork" / "avatar.png"
OUTPUT = ROOT / "assets" / "ascii" / "avatar.txt"

ASCII_CHARS = " .:+*#%@"
WIDTH = 140
CHAR_ASPECT_RATIO = 0.5


def image_to_ascii(image_path: Path, width: int = WIDTH) -> str:
    """
    Convert image into monochrome ASCII artwork.
    """

    with Image.open(image_path) as source:
        rgba = source.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (0, 0, 0, 255))
        image = Image.alpha_composite(background, rgba).convert("L")

        image = ImageOps.autocontrast(image)
        
        # Compensate for the proportions of monospace characters
        aspect_ratio = image.height / image.width
        height = max(1, round(width * aspect_ratio * CHAR_ASPECT_RATIO))

        image = image.resize(
            (width, height),
            Image.Resampling.LANCZOS
        )

        rows = []

        for y in range(height):
            row = ""

            for x in range(width):
                brightness = image.getpixel((x, y))
                index = brightness * (len(ASCII_CHARS) - 1) // 255
                row += ASCII_CHARS[index]

            rows.append(row)

        return "\n".join(rows)


def main() -> None:
    """
    Generate and save ASCII portrait.
    """

    if not SOURCE.is_file():
        raise FileNotFoundError(f"Source artwork not found: {SOURCE}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    artwork = image_to_ascii(SOURCE)

    OUTPUT.write_text(artwork + "\n", encoding="utf-8")

    print(artwork)
    print(f"\n[OK] ASCII artwork saved to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()