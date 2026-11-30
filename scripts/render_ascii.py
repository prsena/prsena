"""
Render ASCII artwork as an SVG for my Github profile.
"""

from pathlib import Path
from html import escape


ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "assets" / "ascii" / "avatar.txt"
OUTPUT = ROOT / "assets" / "ascii" / "avatar.svg"

FONT_SIZE = 10
CHAR_WIDTH = 6
LINE_HEIGHT = 12
PADDING = 16

COLOUR = "#9CB7D8"


def render_ascii(artwork: str) -> str:
    """
    Convert ASCII text into a transparent SVG.
    """

    rows = artwork.splitlines()

    if not rows:
        raise ValueError("ASCII artwork is empty.")

    columns = max(len(row) for row in rows)

    width = columns * CHAR_WIDTH + PADDING * 2
    height = len(rows) * LINE_HEIGHT + PADDING * 2

    elements = []

    for index, row in enumerate(rows):
        y = PADDING + FONT_SIZE + index * LINE_HEIGHT

        elements.append(
            f'<text x="{PADDING}" y="{y}" xml:space="preserve">'
            f'{escape(row).replace(" ", "&#160;")}</text>'
        )

    content = "\n".join(elements)

    return f'''<svg xmlns="http://www.w3.org/2000/svg"
    width="{width}"
    height="{height}"
    viewBox="0 0 {width} {height}"
    role="img"
    aria-labelledby="title">

    <title id="title">prsena ASCII portrait</title>
    <rect width="100%" height="100%" fill="#0D1117"/>

    <g font-family="'JetBrains Mono', monospace"
       font-size="{FONT_SIZE}"
       fill="{COLOUR}"
       xml:space="preserve">

        {content}

    </g>
</svg>
'''


def main() -> None:
    """
    Generate and save SVG artwork.
    """

    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"ASCII artwork not found: {SOURCE}"
        )

    artwork = SOURCE.read_text(encoding="utf-8")
    svg = render_ascii(artwork)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")

    print(f"[OK] SVG saved to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()