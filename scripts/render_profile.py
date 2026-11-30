"""
Generate a syntax-highlighted YAML profile as an SVG.
"""

from pathlib import Path
from html import escape

import yaml


ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "assets" / "terminal" / "profile.yaml"
OUTPUT = ROOT / "assets" / "terminal" / "profile.svg"

FONT_FAMILY = "monospace"
FONT_SIZE = 14
CHAR_WIDTH = 8.4
LINE_HEIGHT = 19
PADDING = 12

GUTTER_WIDTH = 32
LINE_NUMBER_COLOUR = "#6E7681"

BACKGROUND_COLOUR = "#0D1117"
KEY_COLOUR = "#9CB7D8"
VALUE_COLOUR = "#E8E4DA"
STRING_COLOUR = "#A7C9B5"
PUNCTUATION_COLOUR = "#8B949E"
COMMENT_COLOUR = "#6E7681"


def load_profile() -> list[str]:
    """
    Load and validate the YAML profile.
    """

    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"Profile not found: {SOURCE}"
        )

    content = SOURCE.read_text(encoding="utf-8")

    data = yaml.safe_load(content)

    if not isinstance(data, dict):
        raise ValueError(
            "Profile must contain a YAML mapping."
        )

    if not isinstance(data.get("profile"), dict):
        raise ValueError(
            "Missing or invalid 'profile' mapping."
        )

    return content.splitlines()


def get_canvas_size(lines: list[str]) -> tuple[int, int]:
    """
    Calculate SVG dimensions, including the line number gutter.
    """

    columns = max(len(line) for line in lines)
    rows = len(lines)

    width = round(
        columns * CHAR_WIDTH
        + PADDING * 2
        + GUTTER_WIDTH
    )

    height = rows * LINE_HEIGHT + PADDING * 2

    return width, height


def highlight_line(line: str) -> str:
    """
    Convert a YAML line into syntax-highlighted SVG text.
    """

    stripped = line.lstrip()
    indent = len(line) - len(stripped)

    whitespace = "&#160;" * indent

    if not stripped:
        return ""

    # Comments
    if stripped.startswith("#"):
        return (
            f'{whitespace}'
            f'<tspan fill="{COMMENT_COLOUR}">'
            f'{escape(stripped)}</tspan>'
        )

    # List items
    if stripped.startswith("- "):
        value = stripped[2:]

        return (
            f'{whitespace}'
            f'<tspan fill="{PUNCTUATION_COLOUR}">-</tspan>'
            f'&#160;'
            f'<tspan fill="{VALUE_COLOUR}">'
            f'{escape(value)}</tspan>'
        )

    # YAML keys and values
    if ":" in stripped:
        key, _, value = stripped.partition(":")

        colour = (
            STRING_COLOUR
            if value.strip().startswith(('"', "'"))
            else VALUE_COLOUR
        )

        return (
            f'{whitespace}'
            f'<tspan fill="{KEY_COLOUR}">'
            f'{escape(key)}</tspan>'
            f'<tspan fill="{PUNCTUATION_COLOUR}">:</tspan>'
            f'<tspan fill="{colour}">'
            f'{escape(value).replace(" ", "&#160;")}'
            f'</tspan>'
        )

    return (
        f'{whitespace}'
        f'<tspan fill="{VALUE_COLOUR}">'
        f'{escape(stripped)}</tspan>'
    )


def render_svg(lines: list[str], width: int, height: int) -> str:
    """
    Generate the syntax-highlighted profile SVG.
    """

    elements = []

    for index, line in enumerate(lines):
        y = PADDING + FONT_SIZE + index * LINE_HEIGHT

        # Editor line number
        elements.append(
            f'<text '
            f'x="{PADDING + GUTTER_WIDTH - 10}" '
            f'y="{y}" '
            f'text-anchor="end" '
            f'fill="{LINE_NUMBER_COLOUR}">'
            f'{index + 1}</text>'
        )

        # Syntax-highlighted YAML content
        content = highlight_line(line)

        elements.append(
            f'<text '
            f'x="{PADDING + GUTTER_WIDTH}" '
            f'y="{y}" '
            f'xml:space="preserve">'
            f'{content}</text>'
        )

    content = "\n".join(elements)

    return f'''
<svg xmlns="http://www.w3.org/2000/svg"
     width="{width}"
     height="{height}"
     viewBox="0 0 {width} {height}"
     role="img"
     aria-labelledby="title">

    <title id="title">prsena YAML developer profile</title>

    <rect width="100%"
          height="100%"
          fill="{BACKGROUND_COLOUR}"/>

    <g font-family="{FONT_FAMILY}"
       font-size="{FONT_SIZE}"
       fill="{VALUE_COLOUR}"
       xml:space="preserve">

        {content}

    </g>

</svg>
'''.strip()


def main() -> None:
    """
    Generate and save the YAML profile SVG.
    """

    lines = load_profile()
    width, height = get_canvas_size(lines)

    svg = render_svg(lines, width, height)

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT.write_text(svg, encoding="utf-8")

    file_size = OUTPUT.stat().st_size / 1024

    print("[OK] YAML profile validated")
    print(f"[OK] Profile lines: {len(lines)}")
    print(f"[OK] Canvas size: {width} x {height}")
    print(f"[OK] File size: {file_size:.2f} KB")
    print(f"[OK] SVG saved to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()