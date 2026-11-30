"""
Generate animated ASCII artwork for my GitHub profile.
"""

from pathlib import Path
from html import escape
from dataclasses import dataclass
import random


ROOT = Path(__file__).resolve().parents[1]

ASCII_DIR = ROOT / "assets" / "ascii"
OUTPUT = ASCII_DIR / "particles.svg"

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

RANDOM_SEED = 42
SCATTER_PADDING = 32


@dataclass(frozen=True)
class Particle:
    """
    Represent an individual ASCII character.
    """

    character: str
    x: float
    y: float
    font_size: float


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


def extract_particles(name: str, rows: list[str], width: int, height: int) -> list[Particle]:
    """
    Convert visible ASCII characters into individual particles.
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

    particles = []

    for row_index, row in enumerate(rows):
        for col_index, character in enumerate(row):

            if character.isspace():
                continue

            x = x_offset + col_index * CHAR_WIDTH * scale

            y = y_offset + (
                FONT_SIZE + row_index * LINE_HEIGHT
            ) * scale

            particles.append(
                Particle(
                    character=character,
                    x=x,
                    y=y,
                    font_size=FONT_SIZE * scale,
                )
            )

    return particles


def generate_scatter_positions(count: int, width: int, height: int) -> list[tuple[float, float]]:
    """
    Generate reproducible scatter positions for particles.
    """

    rng = random.Random(RANDOM_SEED)

    positions = []

    for _ in range(count):
        x = rng.uniform(
            SCATTER_PADDING,
            width - SCATTER_PADDING,
        )

        y = rng.uniform(
            SCATTER_PADDING,
            height - SCATTER_PADDING,
        )

        positions.append((x, y))

    return positions


def render_particle_movement(particle: Particle, scatter_x: float, scatter_y: float, name: str) -> str:
    """
    Generate movement animations for an individual particle.
    """

    start, visible, fade_out, end = TIMELINE[name]

    if name == "avatar":
        times = [
            0,
            fade_out,
            end,
            TIMELINE["byte"][3],
            DURATION,
        ]

        x_positions = [
            particle.x,
            particle.x,
            scatter_x,
            scatter_x,
            particle.x,
        ]

        y_positions = [
            particle.y,
            particle.y,
            scatter_y,
            scatter_y,
            particle.y,
        ]

    else:
        times = [
            0,
            start,
            visible,
            fade_out,
            end,
            DURATION,
        ]

        x_positions = [
            scatter_x,
            scatter_x,
            particle.x,
            particle.x,
            scatter_x,
            scatter_x,
        ]

        y_positions = [
            scatter_y,
            scatter_y,
            particle.y,
            particle.y,
            scatter_y,
            scatter_y,
        ]

    key_times = ";".join(
        f"{time / DURATION:.6f}"
        for time in times
    )

    x_values = ";".join(
        f"{x:.2f}" for x in x_positions
    )

    y_values = ";".join(
        f"{y:.2f}" for y in y_positions
    )

    return f'''
        <animate
            attributeName="x"
            values="{x_values}"
            keyTimes="{key_times}"
            dur="{DURATION}s"
            repeatCount="indefinite"
        />
        <animate
            attributeName="y"
            values="{y_values}"
            keyTimes="{key_times}"
            dur="{DURATION}s"
            repeatCount="indefinite"
        />
    '''


def render_particle(particle: Particle, scatter_x: float, scatter_y: float, name: str) -> str:
    """
    Render an individual animated ASCII particle.
    """

    movement = render_particle_movement(
        particle,
        scatter_x,
        scatter_y,
        name,
    )

    return (
        f'<text '
        f'x="{particle.x:.2f}" '
        f'y="{particle.y:.2f}" '
        f'font-size="{particle.font_size:.2f}">'
        f'{escape(particle.character)}'
        f'{movement}'
        f'</text>'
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
    Render an ASCII frame using animated particles.
    """

    particles = extract_particles(
        name, rows, width, height
    )

    positions = generate_scatter_positions(
        len(particles),
        width,
        height,
    )

    content = "\n".join(
        render_particle(
            particle,
            scatter_x,
            scatter_y,
            name,
        )
        for particle, (scatter_x, scatter_y)
        in zip(particles, positions)
    )

    return f'''
    <g id="{name}"
       font-family="monospace"
       fill="{TEXT_COLOUR}"
       opacity="{1 if name == 'avatar' else 0}">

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
    Generate and save particle-based ASCII artwork.
    """

    frames = load_frames()
    width, height = get_canvas_size(frames)

    svg = render_svg(frames, width, height)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")

    file_size = OUTPUT.stat().st_size / 1024

    print(f"[OK] Loaded {len(frames)} frames")
    print(f"[OK] Canvas size: {width} x {height}")
    print(f"[OK] Animation duration: {DURATION}s")
    print(f"[OK] File size: {file_size:.2f} KB")
    print(f"[OK] SVG saved to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()