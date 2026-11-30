"""
Render a terminal-inspired developer toolkit.
"""

from pathlib import Path
from dataclasses import dataclass
import xml.etree.ElementTree as ET
import yaml
import re


ROOT = Path(__file__).resolve().parents[1]

CONFIG = ROOT / "assets" / "terminal" / "tech-stack.yaml"
ICON_DIR = ROOT / "assets" / "icons"
OUTPUT = ROOT / "assets" / "terminal" / "tech-stack.svg"

SVG_NAMESPACE = "http://www.w3.org/2000/svg"

ET.register_namespace("", SVG_NAMESPACE)

BACKGROUND_COLOUR = "#0D1117"
SURFACE_COLOUR = "#161B22"
BORDER_COLOUR = "#30363D"

PRIMARY_COLOUR = "#9CB7D8"
ACCENT_COLOUR = "#A7C9B5"
TEXT_COLOUR = "#E8E4DA"
MUTED_COLOUR = "#6E7681"

FONT_FAMILY = "monospace"

WIDTH = 880
PADDING = 24
GAP = 16

HEADER_HEIGHT = 44
CARD_HEIGHT = 144
CARD_PADDING = 16
CARD_RADIUS = 6

ICON_SIZE = 36
ICON_LABEL_GAP = 12

CATEGORY_FONT_SIZE = 12
LABEL_FONT_SIZE = 11

FOOTER_HEIGHT = 56

@dataclass(frozen=True)
class CardLayout:
    x: int
    y: int
    width: int
    height: int


def load_categories() -> list[dict]:
    """
    Load and validate the toolkit configuration.
    """

    if not CONFIG.exists():
        raise FileNotFoundError(
            f"Configuration not found: {CONFIG}"
        )

    with CONFIG.open(encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError("Invalid toolkit configuration.")

    categories = data.get("categories")

    if not isinstance(categories, list) or not categories:
        raise ValueError("No technology categories found.")

    return categories


def calculate_layout(categories: list[dict]) -> list[CardLayout]:
    """
    Calculate the position and size of each category card.
    """

    layouts = []

    available_width = WIDTH - (2 * PADDING)
    column_width = (available_width - GAP) // 2

    y = HEADER_HEIGHT

    for index, category in enumerate(categories):
        if index == 0:
            layouts.append(
                CardLayout(
                    x=PADDING,
                    y=y,
                    width=available_width,
                    height=CARD_HEIGHT,
                )
            )

            y += CARD_HEIGHT + GAP

        else:
            column = (index - 1) % 2

            x = PADDING + column * (column_width + GAP)

            layouts.append(
                CardLayout(
                    x=x,
                    y=y,
                    width=column_width,
                    height=CARD_HEIGHT,
                )
            )

            if column == 1:
                y += CARD_HEIGHT + GAP

    return layouts


def calculate_height(layouts: list[CardLayout]) -> int:
    """
    Calculate the total SVG canvas height.
    """

    bottom = max(
        layout.y + layout.height
        for layout in layouts
    )

    return bottom + GAP + FOOTER_HEIGHT


def svg_element(tag: str, attributes: dict[str, str], text: str | None = None) -> ET.Element:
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
    size: int = 12,
    colour: str = TEXT_COLOUR,
    anchor: str = "start",
) -> None:
    """
    Render a monospace text element.
    """

    element = svg_element(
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

    root.append(element)


def render_header(root: ET.Element) -> None:
    """
    Render the terminal command.
    """

    render_text(
        root,
        "$ ls ~/toolkit",
        x=PADDING,
        y=27,
        size=14,
        colour=ACCENT_COLOUR,
    )


def namespace_icon_ids(root: ET.Element, prefix: str) -> None:
    """
    Prevent identifier conflicts between embedded logos.
    """

    id_map = {}

    for element in root.iter():
        old_id = element.get("id")

        if old_id:
            new_id = f"{prefix}-{old_id}"
            id_map[old_id] = new_id
            element.set("id", new_id)

    for element in root.iter():
        for attribute, value in element.attrib.items():
            value = re.sub(
                r"url\(#([^)]+)\)",
                lambda match: (
                    f"url(#{id_map.get(match[1], match[1])})"
                ),
                value,
            )

            if attribute.split("}")[-1] == "href":
                if value.startswith("#"):
                    old_id = value[1:]

                    if old_id in id_map:
                        value = f"#{id_map[old_id]}"

            element.set(attribute, value)


def load_icon(icon: str, x: float, y: float, size: int = ICON_SIZE) -> ET.Element:
    """
    Load and position an original-colour SVG logo.
    """

    path = ICON_DIR / f"{icon}.svg"

    if not path.exists():
        raise FileNotFoundError(
            f"Technology icon not found: {path}"
        )

    root = ET.parse(path).getroot()

    if root.tag != f"{{{SVG_NAMESPACE}}}svg":
        raise ValueError(f"Invalid SVG icon: {path}")

    root.set("x", str(x))
    root.set("y", str(y))
    root.set("width", str(size))
    root.set("height", str(size))

    root.set(
        "preserveAspectRatio",
        "xMidYMid meet",
    )

    namespace_icon_ids(root, icon)
    return root


def render_technologies(root: ET.Element, category: dict, layout: CardLayout) -> None:
    """
    Render evenly spaced technology logos and labels.
    """

    technologies = category["technologies"]

    if not technologies:
        return

    available_width = (
        layout.width - 2 * CARD_PADDING
    )

    slot_width = (
        available_width / len(technologies)
    )

    icon_y = layout.y + 56

    for index, technology in enumerate(technologies):
        centre_x = (
            layout.x
            + CARD_PADDING
            + slot_width * (index + 0.5)
        )

        icon_x = centre_x - ICON_SIZE / 2

        icon = load_icon(
            technology["icon"],
            x=icon_x,
            y=icon_y,
        )

        root.append(icon)

        label_y = (
            icon_y
            + ICON_SIZE
            + ICON_LABEL_GAP
            + LABEL_FONT_SIZE
        )

        name = technology["name"]

        estimated_width = (len(name) * LABEL_FONT_SIZE * 0.6)

        if estimated_width > slot_width - 8:
            words = name.split()

            for line_index, word in enumerate(words):
                render_text(
                    root,
                    word,
                    x=centre_x,
                    y=label_y + line_index * 13,
                    size=LABEL_FONT_SIZE,
                    colour=TEXT_COLOUR,
                    anchor="middle",
                )

        else:
            render_text(
                root,
                name,
                x=centre_x,
                y=label_y,
                size=LABEL_FONT_SIZE,
                colour=TEXT_COLOUR,
                anchor="middle",
            )


def render_card(root: ET.Element, category: dict, layout: CardLayout, index: int) -> None:
    """
    Render a category card and its heading.
    """

    root.append(
        svg_element(
            "rect",
            {
                "x": str(layout.x),
                "y": str(layout.y),
                "width": str(layout.width),
                "height": str(layout.height),
                "rx": str(CARD_RADIUS),
                "fill": SURFACE_COLOUR,
                "stroke": BORDER_COLOUR,
                "stroke-width": "1",
            },
        )
    )

    render_text(
        root,
        f"{index:02d} / {category['name']}",
        x=layout.x + CARD_PADDING,
        y=layout.y + 24,
        size=CATEGORY_FONT_SIZE,
        colour=PRIMARY_COLOUR,
    )

    root.append(
        svg_element(
            "line",
            {
                "x1": str(layout.x + CARD_PADDING),
                "y1": str(layout.y + 36),
                "x2": str(
                    layout.x + layout.width - CARD_PADDING
                ),
                "y2": str(layout.y + 36),
                "stroke": BORDER_COLOUR,
                "stroke-width": "1",
            },
        )
    )

    render_technologies(root, category, layout)


def render_footer(root: ET.Element, height: int, total: int) -> None:
    """
    Render the technology count and terminal prompt.
    """

    render_text(
        root,
        f"{total} technologies loaded successfully.",
        x=PADDING,
        y=height - 43,
        colour=MUTED_COLOUR,
    )

    render_text(
        root,
        "$ _",
        x=PADDING,
        y=height - 20,
        size=14,
        colour=ACCENT_COLOUR,
    )


def render_tech_stack(categories: list[dict], layouts: list[CardLayout]) -> ET.Element:
    """
    Compose the complete toolkit SVG.
    """

    height = calculate_height(layouts)

    total = sum(
        len(category["technologies"])
        for category in categories
    )

    root = svg_element(
        "svg",
        {
            "width": str(WIDTH),
            "height": str(height),
            "viewBox": f"0 0 {WIDTH} {height}",
            "role": "img",
            "aria-labelledby": "toolkit-title",
        },
    )

    root.append(
        svg_element(
            "title",
            {"id": "toolkit-title"},
            "Developer toolkit",
        )
    )

    root.append(
        svg_element(
            "rect",
            {
                "width": str(WIDTH),
                "height": str(height),
                "fill": BACKGROUND_COLOUR,
            },
        )
    )

    render_header(root)

    for index, (category, layout) in enumerate(
        zip(categories, layouts),
        start=1,
    ):
        render_card(root, category, layout, index)

    render_footer(root, height, total)

    return root


def main() -> None:
    categories = load_categories()
    layouts = calculate_layout(categories)

    root = render_tech_stack(categories, layouts)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    tree = ET.ElementTree(root)

    tree.write(
        OUTPUT,
        encoding="utf-8",
        xml_declaration=True,
    )

    total = sum(
        len(category["technologies"])
        for category in categories
    )

    height = calculate_height(layouts)

    print(f"Categories: {len(categories)}")
    print(f"Technologies: {total}")
    print(f"Dimensions: {WIDTH} x {height}")
    print(f"File size: {OUTPUT.stat().st_size / 1024:.2f} KB")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()