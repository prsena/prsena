"""
Render GitHub statistics as a terminal-style SVG.
"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "assets" / "stats" / "github-stats.json"
OUTPUT = ROOT / "assets" / "stats" / "github-stats.svg"

SVG_NAMESPACE = "http://www.w3.org/2000/svg"

ET.register_namespace("", SVG_NAMESPACE)


# Design system

BACKGROUND_COLOUR = "#0D1117"
SURFACE_COLOUR = "#161B22"
BORDER_COLOUR = "#30363D"

PRIMARY_COLOUR = "#9CB7D8"
ACCENT_COLOUR = "#A7C9B5"
TEXT_COLOUR = "#E8E4DA"
MUTED_COLOUR = "#6E7681"

FONT_FAMILY = "monospace"


# Layout

WIDTH = 880
HEIGHT = 310

PADDING = 24
GAP = 16

HEADER_HEIGHT = 44

CARD_WIDTH = (WIDTH - 2 * PADDING - GAP) // 2
CARD_HEIGHT = 210
CARD_PADDING = 16
CARD_RADIUS = 6

CATEGORY_FONT_SIZE = 12
LABEL_FONT_SIZE = 12

ACTIVITY_X = PADDING
LANGUAGES_X = PADDING + CARD_WIDTH + GAP
CARD_Y = HEADER_HEIGHT

ACTIVITY_METRICS = [
    ("stars", "Total stars", "star"),
    ("commits", "Commits (last year)", "commit"),
    ("pull_requests", "Pull requests", "pull-request"),
    ("issues", "Total issues", "issue"),
    ("contributed_to", "Contributed to (last year)", "repository"),
]

ACTIVITY_ICONS = {
    "star": (
        "M12 2 15.09 8.26 22 9.27 "
        "17 14.14 18.18 21.02 12 17.77 "
        "5.82 21.02 7 14.14 2 9.27 "
        "8.91 8.26 Z"
    ),
    "commit": (
        "M2 12 H8 M16 12 H22 "
        "M12 8 A4 4 0 1 0 12 16 "
        "A4 4 0 1 0 12 8"
    ),
    "pull-request": (
        "M6 6 V18 M18 18 V11 "
        "Q18 6 13 6 H11 "
        "M14 3 L11 6 L14 9 "
        "M6 2 A2 2 0 1 0 6 6 "
        "A2 2 0 1 0 6 2 "
        "M6 18 A2 2 0 1 0 6 22 "
        "A2 2 0 1 0 6 18 "
        "M18 18 A2 2 0 1 0 18 22 "
        "A2 2 0 1 0 18 18"
    ),
    "issue": (
        "M12 2 A10 10 0 1 0 12 22 "
        "A10 10 0 1 0 12 2 "
        "M12 7 V13 M12 17 H12.01"
    ),
    "repository": (
        "M5 3 H20 V19 H5 "
        "Q2 19 2 16 V6 Q2 3 5 3 "
        "M5 3 V15 H20 "
        "M7 19 V22 L10 20 L13 22 V19"
    ),
}

ACTIVITY_ROW_HEIGHT = 29
ACTIVITY_ICON_SIZE = 16

LANGUAGE_COLOURS = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "CSS": "#563D7C",
    "HTML": "#E34C26",
    "Java": "#B07219",
    "Kotlin": "#A97BFF",
    "C": "#555555",
    "C++": "#F34B7D",
    "Shell": "#89E051",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
}

DEFAULT_LANGUAGE_COLOUR = "#8B949E"

LANGUAGE_BAR_HEIGHT = 8
LANGUAGE_BAR_RADIUS = 4

LANGUAGE_ROW_HEIGHT = 25
LANGUAGE_DOT_RADIUS = 4

MAX_DISPLAY_LANGUAGES = 5


def load_statistics() -> dict:
    """
    Load and validate the GitHub statistics file.
    """

    if not SOURCE.exists():
        raise FileNotFoundError(
            f"Statistics file not found: {SOURCE}\n"
            "Run scripts/fetch_stats.py first."
        )

    statistics = json.loads(
        SOURCE.read_text(encoding="utf-8")
    )

    if not isinstance(statistics, dict):
        raise ValueError(
            "Statistics must contain a JSON object."
        )

    required_fields = {
        "username",
        "updated_at",
        "activity",
        "languages",
    }

    missing_fields = required_fields - statistics.keys()

    if missing_fields:
        raise ValueError(
            f"Missing statistics fields: "
            f"{', '.join(sorted(missing_fields))}"
        )

    if not isinstance(statistics["activity"], dict):
        raise ValueError("Activity must be a dictionary.")

    if not isinstance(statistics["languages"], list):
        raise ValueError("Languages must be a list.")

    return statistics


def svg_element(tag: str, attributes: dict, text: str | None = None) -> ET.Element:
    """
    Create a namespaced SVG element.
    """

    element = ET.Element(
        f"{{{SVG_NAMESPACE}}}{tag}",
        attributes,
    )

    if text is not None:
        element.text = text

    return element


def render_text(
    root: ET.Element,
    text: str,
    x: float,
    y: float,
    size: int = LABEL_FONT_SIZE,
    colour: str = TEXT_COLOUR,
    anchor: str = "start",
) -> None:
    """
    Render text inside the SVG.
    """

    root.append(
        svg_element(
            "text",
            {
                "x": str(x),
                "y": str(y),
                "font-family": FONT_FAMILY,
                "font-size": str(size),
                "fill": colour,
                "text-anchor": anchor,
            },
            text,
        )
    )


def render_activity_icon(root: ET.Element, icon: str, x: float, y: float) -> None:
    """
    Render a vector activity icon.
    """

    scale = ACTIVITY_ICON_SIZE / 24

    root.append(
        svg_element(
            "path",
            {
                "d": ACTIVITY_ICONS[icon],
                "transform": (
                    f"translate({x} {y}) "
                    f"scale({scale})"
                ),
                "fill": "none",
                "stroke": ACCENT_COLOUR,
                "stroke-width": "1.7",
                "stroke-linecap": "round",
                "stroke-linejoin": "round",
            },
        )
    )


def render_header(root: ET.Element) -> None:
    """
    Render the terminal command header.
    """

    render_text(
        root,
        "$ git stats",
        x=PADDING,
        y=27,
        size=14,
        colour=ACCENT_COLOUR,
    )


def render_card(root: ET.Element, x: int, y: int, title: str, height: int = CARD_HEIGHT) -> None:
    """
    Render a statistics card container.
    """

    root.append(
        svg_element(
            "rect",
            {
                "x": str(x),
                "y": str(y),
                "width": str(CARD_WIDTH),
                "height": str(height),
                "rx": str(CARD_RADIUS),
                "fill": SURFACE_COLOUR,
                "stroke": BORDER_COLOUR,
                "stroke-width": "1",
            },
        )
    )

    render_text(
        root,
        title,
        x=x + CARD_PADDING,
        y=y + 24,
        size=CATEGORY_FONT_SIZE,
        colour=PRIMARY_COLOUR,
    )

    root.append(
        svg_element(
            "line",
            {
                "x1": str(x + CARD_PADDING),
                "y1": str(y + 36),
                "x2": str(x + CARD_WIDTH - CARD_PADDING),
                "y2": str(y + 36),
                "stroke": BORDER_COLOUR,
                "stroke-width": "1",
            },
        )
    )


def render_activity(root: ET.Element, activity: dict) -> None:
    """
    Populate the GitHub activity card.
    """

    label_x = ACTIVITY_X + CARD_PADDING + 26

    value_x = (
        ACTIVITY_X + CARD_WIDTH - CARD_PADDING
    )

    first_row_y = CARD_Y + 64

    for index, (key, label, icon) in enumerate(
        ACTIVITY_METRICS
    ):
        value = activity[key]

        if type(value) is not int or value < 0:
            raise ValueError(
                f"Invalid activity value: {key}"
            )

        row_y = (
            first_row_y
            + index * ACTIVITY_ROW_HEIGHT
        )

        render_activity_icon(
            root,
            icon=icon,
            x=ACTIVITY_X + CARD_PADDING,
            y=row_y - 13,
        )

        render_text(
            root,
            label,
            x=label_x,
            y=row_y,
            colour=TEXT_COLOUR,
        )

        render_text(
            root,
            f"{value:,}",
            x=value_x,
            y=row_y,
            colour=TEXT_COLOUR,
            anchor="end",
        )


def render_footer(root: ET.Element, height: int) -> None:
    """
    Render the terminal status and prompt.
    """

    render_text(
        root,
        "Statistics loaded successfully.",
        x=PADDING,
        y=height - 36,
        size=11,
        colour=MUTED_COLOUR,
    )

    render_text(
        root,
        "$ _",
        x=PADDING,
        y=height - 13,
        colour=ACCENT_COLOUR,
    )


def prepare_languages(languages: list[dict]) -> list[dict]:
    """
    Prepare language statistics for display.
    """

    sorted_languages = sorted(
        languages,
        key=lambda language: language["bytes"],
        reverse=True,
    )

    total_bytes = sum(
        language["bytes"]
        for language in sorted_languages
    )

    if total_bytes == 0:
        return []

    if len(sorted_languages) > MAX_DISPLAY_LANGUAGES:
        visible = sorted_languages[
            :MAX_DISPLAY_LANGUAGES - 1
        ]

        remaining = sorted_languages[
            MAX_DISPLAY_LANGUAGES - 1:
        ]

        visible.append({
            "name": "Other",
            "bytes": sum(
                language["bytes"]
                for language in remaining
            ),
        })
    else:
        visible = sorted_languages

    return [
        {
            "name": language["name"],
            "bytes": language["bytes"],
            "percentage": (
                language["bytes"] / total_bytes * 100
            ),
            "colour": LANGUAGE_COLOURS.get(
                language["name"],
                DEFAULT_LANGUAGE_COLOUR,
            ),
        }
        for language in visible
    ]


def render_statistics(statistics: dict) -> ET.Element:
    """
    Compose the GitHub statistics dashboard.
    """

    root = svg_element(
        "svg",
        {
            "width": str(WIDTH),
            "height": str(HEIGHT),
            "viewBox": f"0 0 {WIDTH} {HEIGHT}",
            "role": "img",
            "aria-labelledby": "stats-title",
        },
    )

    root.append(
        svg_element(
            "title",
            {"id": "stats-title"},
            f"{statistics['username']}'s GitHub statistics",
        )
    )

    root.append(
        svg_element(
            "rect",
            {
                "width": str(WIDTH),
                "height": str(HEIGHT),
                "fill": BACKGROUND_COLOUR,
            },
        )
    )

    render_header(root)

    render_card(
        root,
        x=ACTIVITY_X,
        y=CARD_Y,
        title="01 / github activity",
    )

    render_activity(
        root,
        statistics["activity"],
    )

    render_card(
        root,
        x=LANGUAGES_X,
        y=CARD_Y,
        title="02 / most used languages",
    )

    render_languages(
        root,
        statistics["languages"],
    )

    render_footer(root, HEIGHT)

    return root


def render_language_bar(root: ET.Element, languages: list[dict]) -> None:
    """
    Render the proportional language distribution bar.
    """

    bar_x = LANGUAGES_X + CARD_PADDING
    bar_y = CARD_Y + 50

    bar_width = CARD_WIDTH - 2 * CARD_PADDING

    clip_id = "language-bar-clip"

    clip = svg_element(
        "clipPath",
        {"id": clip_id},
    )

    clip.append(
        svg_element(
            "rect",
            {
                "x": str(bar_x),
                "y": str(bar_y),
                "width": str(bar_width),
                "height": str(LANGUAGE_BAR_HEIGHT),
                "rx": str(LANGUAGE_BAR_RADIUS),
            },
        )
    )

    root.append(clip)

    group = svg_element(
        "g",
        {"clip-path": f"url(#{clip_id})"},
    )

    current_x = bar_x

    for language in languages:
        segment_width = (
            bar_width
            * language["percentage"]
            / 100
        )

        group.append(
            svg_element(
                "rect",
                {
                    "x": str(current_x),
                    "y": str(bar_y),
                    "width": str(segment_width),
                    "height": str(LANGUAGE_BAR_HEIGHT),
                    "fill": language["colour"],
                },
            )
        )

        current_x += segment_width

    root.append(group)


def render_language_legend(root: ET.Element, languages: list[dict]) -> None:
    """
    Render language names and percentages.
    """

    dot_x = (
        LANGUAGES_X
        + CARD_PADDING
        + LANGUAGE_DOT_RADIUS
    )

    label_x = LANGUAGES_X + CARD_PADDING + 18

    value_x = (
        LANGUAGES_X
        + CARD_WIDTH
        - CARD_PADDING
    )

    first_row_y = CARD_Y + 84

    for index, language in enumerate(languages):
        row_y = (
            first_row_y
            + index * LANGUAGE_ROW_HEIGHT
        )

        root.append(
            svg_element(
                "circle",
                {
                    "cx": str(dot_x),
                    "cy": str(row_y - 4),
                    "r": str(LANGUAGE_DOT_RADIUS),
                    "fill": language["colour"],
                },
            )
        )

        render_text(
            root,
            language["name"],
            x=label_x,
            y=row_y,
        )

        render_text(
            root,
            f"{language['percentage']:.2f}%",
            x=value_x,
            y=row_y,
            anchor="end",
        )


def render_languages(root: ET.Element, languages: list[dict]) -> None:
    """
    Populate the language statistics card.
    """

    prepared = prepare_languages(languages)

    if not prepared:
        render_text(
            root,
            "No language data available.",
            x=LANGUAGES_X + CARD_PADDING,
            y=CARD_Y + 64,
            colour=MUTED_COLOUR,
        )

        return

    render_language_bar(root, prepared)

    render_language_legend(root, prepared)


def main() -> None:
    """
    Generate the GitHub statistics SVG.
    """

    statistics = load_statistics()

    print("GitHub statistics loaded successfully!")

    root = render_statistics(statistics)

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    ET.ElementTree(root).write(
        OUTPUT,
        encoding="utf-8",
        xml_declaration=True,
    )

    file_size = OUTPUT.stat().st_size / 1024

    print("\nRenderer configuration")
    print("----------------------")
    print(f"Username: {statistics['username']}")
    print(f"Canvas: {WIDTH} x {HEIGHT}")
    print(f"Card dimensions: {CARD_WIDTH} x {CARD_HEIGHT}")
    print(f"Card gap: {GAP}")
    print(f"Languages found: {len(statistics['languages'])}")
    print(f"File size: {file_size:.2f} KB")
    print(f"Output: {OUTPUT.relative_to(ROOT)}")

    print("\nStatistics SVG generated successfully!")


if __name__ == "__main__":
    main()