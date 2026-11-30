"""
Generate animated ASCII artwork for my GitHub profile.
"""

from pathlib import Path
from html import escape


ROOT = Path(__file__).resolve().parents[1]

ASCII_DIR = ROOT / "assets" / "ascii"
OUTPUT = ASCII_DIR / "animated.svg"

FRAMES = {
    "avatar": ASCII_DIR / "avatar.txt",
    "code": ASCII_DIR / "code.txt",
    "byte": ASCII_DIR / "byte.txt",
}

FONT_SIZE = 10
CHAR_WIDTH = 6
LINE_HEIGHT = 12
PADDING = 16
MAX_FRAME_SCALE = 6.0
FRAME_FILL_RATIO = 0.85

TEXT_COLOUR = "#9CB7D8"
BACKGROUND_COLOUR = "#0D1117"

DURATION = 9

TIMELINE = {
    "avatar": (0, 0, 3, 3.5),
    "code": (3.5, 4, 5.5, 6),
    "byte": (6, 6.5, 8, 8.5),
}


def load_frames() -> dict[str, list[str]]:
    """
    Load ASCII artwork from each frame file.
    """

    frames = {}

    for name, path in FRAMES.items():
        if not path.is_file():
            raise FileNotFoundError(
                f"Frame not found: {path}"
            )

        rows = path.read_text(encoding="utf-8").splitlines()

        if not rows or not any(row.strip() for row in rows):
            raise ValueError(f"Frame is empty: {name}")

        frames[name] = rows

    return frames


def get_canvas_size(frames: dict[str, list[str]]) -> tuple[int, int]:
    """
    Calculate a shared canvas size for all frames.
    """

    columns = max(
        len(row)
        for rows in frames.values()
        for row in rows
    )

    rows = max(
        len(frame) for frame in frames.values()
    )
    width = columns * CHAR_WIDTH + PADDING * 2
    height = rows * LINE_HEIGHT + PADDING * 2

    return width, height


def get_frame_scale(rows: list[str], width: int, height: int) -> float:
    """
    Calculate the scale needed to fit a frame within the shared canvas.
    """

    frame_width = max(len(row) for row in rows) * CHAR_WIDTH
    frame_height = len(rows) * LINE_HEIGHT

    available_width = (width - PADDING * 2) * FRAME_FILL_RATIO
    available_height = (height - PADDING * 2) * FRAME_FILL_RATIO

    width_scale = available_width / frame_width
    height_scale = available_height / frame_height

    return min(
        width_scale,
        height_scale,
        MAX_FRAME_SCALE,
    )


def render_animation(name: str) -> str:
    """
    Generate an SVG opacity animation for a frame.
    """

    start, visible, fade_out, end = TIMELINE[name]

    if name == "avatar":
        times = [0, fade_out, end, TIMELINE["byte"][3], DURATION]
        values = [1, 1, 0, 0, 1]

    else:
        times = [0, start, visible, fade_out, end, DURATION]
        values = [0, 0, 1, 1, 0, 0]

    key_times = ";".join(
        f"{time / DURATION:.6f}"
        for time in times
    )

    opacity_values = ";".join(
        str(value) for value in values
    )

    return f'''
    <animate
        attributeName="opacity"
        values="{opacity_values}"
        keyTimes="{key_times}"
        dur="{DURATION}s"
        repeatCount="indefinite"
        calcMode="linear"
    />
    '''


def render_frame(name: str, rows: list[str], width: int, height: int) -> str:
    """
    Render and centre an ASCII frame within the canvas.
    """

    scale = (
        1.0
        if name == "avatar"
        else get_frame_scale(rows, width, height)
    )

    frame_width = max(len(row) for row in rows) * CHAR_WIDTH
    frame_height = len(rows) * LINE_HEIGHT

    x_offset = (width - frame_width * scale) / 2
    y_offset = (height - frame_height * scale) / 2

    elements = []

    for index, row in enumerate(rows):
        y = FONT_SIZE + index * LINE_HEIGHT

        text = escape(row).replace(" ", "&#160;")

        elements.append(
            f'<text x="0" y="{y}" xml:space="preserve">'
            f'{text}</text>'
        )

    content = "\n".join(elements)

    return f'''
    <g id="{name}"
       transform="translate({x_offset} {y_offset}) scale({scale})"
       font-family="monospace"
       font-size="{FONT_SIZE}"
       fill="{TEXT_COLOUR}"
       xml:space="preserve">
        {render_animation(name)}
        {content}
    </g>
    '''


def render_svg(frames: dict[str, list[str]], width: int, height: int) -> str:
    """
    Generate the complete animated SVG.
    """

    content = "\n".join(
        render_frame(name, rows, width, height)
        for name, rows in frames.items()
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg"
        width="{width}"
        height="{height}"
        viewBox="0 0 {width} {height}"
        role="img"
        aria-labelledby="title">

        <title id="title">prsena animated ASCII artwork</title>

        <rect
            width="100%"
            height="100%"
            fill="{BACKGROUND_COLOUR}"
        />

        {content}

    </svg>
    '''


def main() -> None:
    """
    Generate and save animated ASCII artwork.
    """

    frames = load_frames()
    width, height = get_canvas_size(frames)

    svg = render_svg(frames, width, height)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")

    print(f"[OK] Loaded {len(frames)} frames")
    print(f"[OK] Canvas size: {width} x {height}")
    print(f"[OK] Animation duration: {DURATION}s")
    print(f"[OK] SVG saved to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()