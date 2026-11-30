"""
Render terminal-style social links and footer.
"""

import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = ROOT / "assets" / "socials"
ICON_DIR = ROOT / "assets" / "icons"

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
PADDING = 24
GAP = 16

HEADER_HEIGHT = 44
FOOTER_HEIGHT = 84

CARD_WIDTH = (WIDTH - 2 * PADDING - GAP) // 2
CARD_HEIGHT = 64
CARD_RADIUS = 6
CARD_PADDING = 16

ICON_SIZE = 24
LABEL_FONT_SIZE = 14

SOCIALS = [
    {
        "name": "linkedin",
        "icon": "linkedin",
        "filename": "linkedin.svg",
    },
    {
        "name": "github",
        "icon": "github",
        "filename": "github.svg",
    },
]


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
    Render text inside an SVG.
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


def create_canvas(width: int, height: int, title: str) -> ET.Element:
    """
    Create a reusable SVG canvas.
    """

    root = svg_element(
        "svg",
        {
            "width": str(width),
            "height": str(height),
            "viewBox": f"0 0 {width} {height}",
            "role": "img",
            "aria-labelledby": "svg-title",
        },
    )

    root.append(
        svg_element(
            "title",
            {"id": "svg-title"},
            title,
        )
    )

    root.append(
        svg_element(
            "rect",
            {
                "width": str(width),
                "height": str(height),
                "fill": BACKGROUND_COLOUR,
            },
        )
    )

    return root


def render_social_icon(root: ET.Element, icon: str, x: float, y: float) -> None:
    """
    Embed an original social platform SVG logo.
    """

    path = ICON_DIR / f"{icon}.svg"

    if not path.exists():
        raise FileNotFoundError(
            f"Social icon not found: {path}"
        )

    logo = ET.parse(path).getroot()

    if logo.tag != f"{{{SVG_NAMESPACE}}}svg":
        raise ValueError(
            f"Invalid SVG icon: {path}"
        )

    logo.set("x", str(x))
    logo.set("y", str(y))
    logo.set("width", str(ICON_SIZE))
    logo.set("height", str(ICON_SIZE))

    logo.set(
        "preserveAspectRatio",
        "xMidYMid meet",
    )

    # Improve GitHub logo contrast on dark backgrounds.
    if icon == "github":
        logo.set("fill", TEXT_COLOUR)

        for element in logo.iter():
            if element.tag == f"{{{SVG_NAMESPACE}}}path":
                if element.get("fill") != "none":
                    element.set("fill", TEXT_COLOUR)

    root.append(logo)


def render_social_card(social: dict) -> ET.Element:
    """
    Render an individual social platform card.
    """

    name = social["name"]

    root = create_canvas(
        CARD_WIDTH,
        CARD_HEIGHT,
        f"Visit my {name} profile",
    )

    root.append(
        svg_element(
            "rect",
            {
                "x": "0.5",
                "y": "0.5",
                "width": str(CARD_WIDTH - 1),
                "height": str(CARD_HEIGHT - 1),
                "rx": str(CARD_RADIUS),
                "fill": SURFACE_COLOUR,
                "stroke": BORDER_COLOUR,
                "stroke-width": "1",
            },
        )
    )

    icon_y = (CARD_HEIGHT - ICON_SIZE) / 2

    render_social_icon(
        root,
        icon=social["icon"],
        x=CARD_PADDING,
        y=icon_y,
    )

    render_text(
        root,
        name,
        x=CARD_PADDING + ICON_SIZE + 14,
        y=(CARD_HEIGHT + LABEL_FONT_SIZE) / 2 - 2,
    )

    render_external_link(
        root,
        x=CARD_WIDTH - CARD_PADDING - 16,
        y=(CARD_HEIGHT - 16) / 2,
    )

    return root


def render_external_link(root: ET.Element, x: float, y: float) -> None:
    """
    Render an external link indicator.
    """

    root.append(
        svg_element(
            "path",
            {
                "d": "M3 13 L13 3 M3 3 H13 V13",
                "transform": f"translate({x} {y})",
                "fill": "none",
                "stroke": MUTED_COLOUR,
                "stroke-width": "1.5",
                "stroke-linecap": "round",
                "stroke-linejoin": "round",
            },
        )
    )


def render_header() -> ET.Element:
    """
    Render the social links terminal header.
    """

    root = create_canvas(
        WIDTH,
        HEADER_HEIGHT,
        "Social links",
    )

    render_text(
        root,
        "$ ls ~/socials",
        x=PADDING,
        y=27,
        colour=ACCENT_COLOUR,
    )

    return root


def render_footer() -> ET.Element:
    """
    Render the terminal session exit footer.
    """

    root = create_canvas(
        WIDTH,
        FOOTER_HEIGHT,
        "Terminal session ended",
    )

    root.append(
        svg_element(
            "line",
            {
                "x1": str(PADDING),
                "y1": "12",
                "x2": str(WIDTH - PADDING),
                "y2": "12",
                "stroke": BORDER_COLOUR,
                "stroke-width": "1",
            },
        )
    )

    render_text(
        root,
        "$ exit",
        x=PADDING,
        y=39,
        size=14,
        colour=ACCENT_COLOUR,
    )

    render_text(
        root,
        "Session ended. Thanks for stopping by! ♡",
        x=PADDING,
        y=63,
        size=12,
        colour=MUTED_COLOUR,
    )

    return root


def save_svg(root: ET.Element, filename: str) -> None:
    """
    Save a generated SVG asset.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output = OUTPUT_DIR / filename

    ET.ElementTree(root).write(
        output,
        encoding="utf-8",
        xml_declaration=True,
    )

    file_size = output.stat().st_size / 1024

    print(
        f"Generated: {filename} "
        f"({file_size:.2f} KB)"
    )


def main() -> None:
    """
    Generate terminal-style social assets.
    """

    print("Generating social links...")

    header = render_header()

    save_svg(header, "header.svg")

    for social in SOCIALS:
        card = render_social_card(social)

        save_svg(
            card,
            social["filename"],
        )

    footer = render_footer()

    save_svg(footer, "footer.svg")

    print("\nRenderer configuration")
    print("----------------------")
    print(f"Canvas width: {WIDTH}")
    print(f"Card width: {CARD_WIDTH}")
    print(f"Card height: {CARD_HEIGHT}")
    print(f"Card gap: {GAP}")
    print(f"Social platforms: {len(SOCIALS)}")
    print(f"Assets generated: {len(SOCIALS) + 2}")

    print("\nSocial assets generated successfully!")


if __name__ == "__main__":
    main()