"""
Generate an animated SVG typewriter tagline.
"""

from pathlib import Path
from html import escape


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "terminal" / "tagline.svg"

TAGLINE = "student by day, developer by night."

WIDTH = 880
HEIGHT = 56

FONT_FAMILY = "monospace"
FONT_SIZE = 16
CHAR_WIDTH = FONT_SIZE * 0.6

BACKGROUND_COLOUR = "#0D1117"
TEXT_COLOUR = "#9CB7D8"
CURSOR_COLOUR = "#A7C9B5"

TYPE_INTERVAL = 0.08
DELETE_INTERVAL = 0.04
HOLD_DURATION = 3.5
RESET_DURATION = 0.8
BLINK_DURATION = 1.0


def build_timeline() -> list[tuple[float, int]]:
    """
    Build the typing, holding, and deleting timeline.
    """

    timeline = [(0.0, 0)]
    current_time = 0.0

    # Type one character at a time
    for count in range(1, len(TAGLINE) + 1):
        current_time += TYPE_INTERVAL
        timeline.append((current_time, count))

    # Hold the completed tagline
    current_time += HOLD_DURATION
    timeline.append((current_time, len(TAGLINE)))

    # Delete one character at a time
    for count in range(len(TAGLINE) - 1, -1, -1):
        current_time += DELETE_INTERVAL
        timeline.append((current_time, count))

    # Pause before restarting
    current_time += RESET_DURATION
    timeline.append((current_time, 0))

    return timeline


def calculate_positions() -> tuple[float, float]:
    """
    Calculate the centred text origin and baseline.
    """

    text_width = len(TAGLINE) * CHAR_WIDTH
    cursor_width = CHAR_WIDTH

    start_x = (WIDTH - text_width - cursor_width) / 2
    baseline_y = (HEIGHT + FONT_SIZE) / 2

    return start_x, baseline_y


def render_animated_text(timeline: list[tuple[float, int]], start_x: float, baseline_y: float) -> str:
    """
    Render the tagline with animated character visibility.
    """

    duration = timeline[-1][0]

    key_times = ";".join(
        f"{time / duration:.8f}"
        for time, _ in timeline
    )

    elements = []

    for index, character in enumerate(TAGLINE):
        x = start_x + index * CHAR_WIDTH

        opacity_values = ";".join(
            "1" if count > index else "0"
            for _, count in timeline
        )

        elements.append(
            f'<text x="{x:.2f}" y="{baseline_y:.2f}" '
            f'opacity="0" xml:space="preserve">'
            f'{escape(character)}'
            f'<animate attributeName="opacity" '
            f'values="{opacity_values}" '
            f'keyTimes="{key_times}" '
            f'dur="{duration:.2f}s" '
            f'calcMode="discrete" '
            f'repeatCount="indefinite"/>'
            f'</text>'
        )

    return "\n".join(elements)


def render_cursor(timeline: list[tuple[float, int]], start_x: float, baseline_y: float) -> str:
    """
    Render a moving, blinking terminal cursor.
    """

    duration = timeline[-1][0]

    key_times = ";".join(
        f"{time / duration:.8f}"
        for time, _ in timeline
    )

    x_values = ";".join(
        f"{start_x + count * CHAR_WIDTH:.2f}"
        for _, count in timeline
    )

    return f"""
    <rect
        x="{start_x:.2f}"
        y="{baseline_y - FONT_SIZE:.2f}"
        width="{CHAR_WIDTH:.2f}"
        height="{FONT_SIZE + 2}"
        fill="{CURSOR_COLOUR}"
    >
        <animate
            attributeName="x"
            values="{x_values}"
            keyTimes="{key_times}"
            dur="{duration:.2f}s"
            calcMode="discrete"
            repeatCount="indefinite"
        />

        <animate
            attributeName="opacity"
            values="1;0;1"
            keyTimes="0;0.5;1"
            dur="{BLINK_DURATION}s"
            calcMode="discrete"
            repeatCount="indefinite"
        />
    </rect>
    """


def render_svg() -> str:
    """
    Generate the complete animated tagline SVG.
    """

    timeline = build_timeline()
    start_x, baseline_y = calculate_positions()

    animated_text = render_animated_text(
        timeline,
        start_x,
        baseline_y,
    )

    cursor = render_cursor(
        timeline,
        start_x,
        baseline_y,
    )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg
    xmlns="http://www.w3.org/2000/svg"
    width="{WIDTH}"
    height="{HEIGHT}"
    viewBox="0 0 {WIDTH} {HEIGHT}"
    role="img"
    aria-labelledby="tagline-title"
>
    <title id="tagline-title">{escape(TAGLINE)}</title>

    <rect
        width="{WIDTH}"
        height="{HEIGHT}"
        fill="{BACKGROUND_COLOUR}"
    />

    <g
        font-family="{FONT_FAMILY}"
        font-size="{FONT_SIZE}"
        fill="{TEXT_COLOUR}"
    >
        {animated_text}
    </g>

    {cursor}
</svg>
"""


def main() -> None:
    """
    Generate and save the animated tagline.
    """

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    svg = render_svg()

    OUTPUT.write_text(svg, encoding="utf-8")

    timeline = build_timeline()
    file_size = OUTPUT.stat().st_size / 1024

    print(f"Tagline: {TAGLINE}")
    print(f"Characters: {len(TAGLINE)}")
    print(f"Dimensions: {WIDTH} x {HEIGHT}")
    print(f"Animation duration: {timeline[-1][0]:.2f}s")
    print(f"File size: {file_size:.2f} KB")
    print(f"Output: {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()