"""
Generate the terminal-inspired GitHub profile hero.
"""

from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]

ASCII_SOURCE = ROOT / "assets" / "ascii" / "particles.svg"
PROFILE_SOURCE = ROOT / "assets" / "terminal" / "profile.svg"
OUTPUT = ROOT / "assets" / "terminal" / "hero.svg"

SVG_NAMESPACE = "http://www.w3.org/2000/svg"

ET.register_namespace("", SVG_NAMESPACE)

BACKGROUND_COLOUR = "#0D1117"
BORDER_COLOUR = "#30363D"
PRIMARY_COLOUR = "#9CB7D8"
ACCENT_COLOUR = "#A7C9B5"
TEXT_COLOUR = "#E8E4DA"
MUTED_COLOUR = "#6E7681"
SURFACE_COLOUR = "#161B22"

FONT_FAMILY = "monospace"

WIDTH = 880
HEIGHT = 465

PADDING = 24
HEADER_HEIGHT = 44
CONTENT_TOP = 76

ARTWORK_WIDTH = 340
PROFILE_WIDTH = 460
ARTWORK_SIZE = 290

PANEL_HEIGHT = 340
CORNER_LENGTH = 12


def load_svg(path: Path) -> ET.Element:
    """
    Load and validate an existing SVG asset.
    """

    if not path.is_file():
        raise FileNotFoundError(
            f"SVG asset not found: {path}"
        )

    root = ET.parse(path).getroot()

    if root.tag != f"{{{SVG_NAMESPACE}}}svg":
        raise ValueError(
            f"Invalid SVG asset: {path}"
        )

    return root


def embed_svg(path: Path, x: float, y: float, width: float, height: float) -> ET.Element:
    """
    Embed an SVG asset inside the hero canvas.
    """

    root = load_svg(path)

    # Avoid duplicate accessibility IDs
    root.attrib.pop("aria-labelledby", None)

    for child in list(root):
        if child.tag == f"{{{SVG_NAMESPACE}}}title":
            root.remove(child)

    root.set("x", str(x))
    root.set("y", str(y))
    root.set("width", str(width))
    root.set("height", str(height))

    root.set(
        "preserveAspectRatio",
        "xMidYMid meet",
    )

    return root


def svg_element(tag: str, attributes: dict[str, str], text: str | None = None) -> ET.Element:
    """
    Create an SVG element within the SVG namespace.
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
    Render styled terminal text.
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


def render_header(root: ET.Element) -> None:
    """
    Render the terminal window header.
    """

    controls = [
        (24, "#F7768E"),
        (44, "#E0AF68"),
        (64, "#A7C9B5"),
    ]

    for x, colour in controls:
        root.append(
            svg_element(
                "circle",
                {
                    "cx": str(x),
                    "cy": str(HEADER_HEIGHT / 2),
                    "r": "5",
                    "fill": colour,
                },
            )
        )

    root.append(
        svg_element(
            "text",
            {
                "x": str(WIDTH / 2),
                "y": "27",
                "font-family": FONT_FAMILY,
                "font-size": "13",
                "text-anchor": "middle",
                "fill": TEXT_COLOUR,
            },
            "vim profile.yaml",
        )
    )


def render_command(root: ET.Element) -> None:
    """
    Render the terminal command above the profile.
    """

    root.append(
        svg_element(
            "text",
            {
                "x": str(PADDING),
                "y": "68",
                "font-family": FONT_FAMILY,
                "font-size": "15",
                "fill": ACCENT_COLOUR,
            },
            "❯ vim profile.yaml",
        )
    )


def render_status_bar(root: ET.Element, x: float, y: float, width: float) -> None:
    """
    Render a Vim-inspired editor status bar.
    """

    height = 24
    mode_width = 72

    # Status bar background
    root.append(
        svg_element(
            "rect",
            {
                "x": str(x),
                "y": str(y),
                "width": str(width),
                "height": str(height),
                "fill": SURFACE_COLOUR,
            },
        )
    )

    # Vim mode indicator
    root.append(
        svg_element(
            "rect",
            {
                "x": str(x),
                "y": str(y),
                "width": str(mode_width),
                "height": str(height),
                "fill": PRIMARY_COLOUR,
            },
        )
    )

    render_text(
        root,
        "NORMAL",
        x + mode_width / 2,
        y + 16,
        size=12,
        colour=BACKGROUND_COLOUR,
        anchor="middle",
    )

    render_text(
        root,
        "profile.yaml",
        x + mode_width + 12,
        y + 16,
        size=11,
        colour=TEXT_COLOUR,
    )

    render_text(
        root,
        "utf-8 · yaml",
        x + width - 12,
        y + 16,
        size=11,
        colour=MUTED_COLOUR,
        anchor="end",
    )


def render_editor(root: ET.Element) -> None:
    """
    Render the YAML profile inside a Vim-inspired editor.
    """

    x = WIDTH - PADDING - PROFILE_WIDTH
    y = CONTENT_TOP
    width = PROFILE_WIDTH
    height = PANEL_HEIGHT

    # Filename tab
    root.append(
        svg_element(
            "rect",
            {
                "x": str(x),
                "y": str(y - 30),
                "width": str(width),
                "height": "24",
                "rx": "3",
                "fill": SURFACE_COLOUR,
            },
        )
    )

    render_text(
        root,
        "profile.yaml",
        x + 12,
        y - 14,
        size=12,
        colour=PRIMARY_COLOUR,
    )

    render_text(
        root,
        "● online",
        x + width - 12,
        y - 14,
        size=11,
        colour=ACCENT_COLOUR,
        anchor="end",
    )

    # Syntax-highlighted YAML
    profile = embed_svg(
        PROFILE_SOURCE,
        x,
        y,
        width,
        height,
    )

    profile.set(
        "preserveAspectRatio",
        "xMinYMid meet",
    )

    root.append(profile)

    # Editor status bar
    render_status_bar(
        root,
        x,
        y + height + 6,
        width,
    )


def render_hero() -> ET.Element:
    """
    Compose the terminal workspace.
    """

    root = svg_element(
        "svg",
        {
            "width": str(WIDTH),
            "height": str(HEIGHT),
            "viewBox": f"0 0 {WIDTH} {HEIGHT}",
            "role": "img",
            "aria-labelledby": "hero-title",
        },
    )

    root.append(
        svg_element(
            "title",
            {"id": "hero-title"},
            "prsena.exe developer profile",
        )
    )

    root.append(
        svg_element(
            "rect",
            {
                "width": "100%",
                "height": "100%",
                "fill": BACKGROUND_COLOUR,
            },
        )
    )

    render_header(root)
    render_visual_map(root)
    render_editor(root)

    return root


def render_corner_brackets(root: ET.Element, x: float, y: float, width: float, height: float) -> None:
    """
    Render technical corner brackets around a panel.
    """

    length = CORNER_LENGTH

    paths = [
        f"M {x} {y + length} V {y} H {x + length}",

        f"M {x + width - length} {y} "
        f"H {x + width} V {y + length}",

        f"M {x} {y + height - length} "
        f"V {y + height} H {x + length}",

        f"M {x + width - length} {y + height} "
        f"H {x + width} V {y + height - length}",
    ]

    for path in paths:
        root.append(
            svg_element(
                "path",
                {
                    "d": path,
                    "fill": "none",
                    "stroke": MUTED_COLOUR,
                    "stroke-width": "1.5",
                },
            )
        )


def render_visual_map(root: ET.Element) -> None:
    """
    Render the animated ASCII artwork panel.
    """

    x = PADDING
    y = CONTENT_TOP
    width = ARTWORK_WIDTH
    height = PANEL_HEIGHT

    render_text(
        root, "VISUAL_MAP",
        x, y - 16,
        size=13,
        colour=PRIMARY_COLOUR,
    )

    render_text(
        root, "ASCII / 9s",
        x + width, y - 16,
        size=11,
        colour=MUTED_COLOUR,
        anchor="end",
    )

    render_corner_brackets(
        root, x, y, width, height
    )

    artwork_x = x + (width - ARTWORK_SIZE) / 2
    artwork_y = y + (height - ARTWORK_SIZE) / 2

    root.append(
        embed_svg(
            ASCII_SOURCE,
            artwork_x,
            artwork_y,
            ARTWORK_SIZE,
            ARTWORK_SIZE,
        )
    )

    render_text(
        root, "FRAME: AUTO",
        x, y + height + 20,
        size=11,
        colour=MUTED_COLOUR,
    )

    render_text(
        root, "RENDER: SVG",
        x + width, y + height + 20,
        size=11,
        colour=MUTED_COLOUR,
        anchor="end",
    )


def main() -> None:
    """
    Generate and save the terminal hero.
    """

    root = render_hero()

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    tree = ET.ElementTree(root)

    tree.write(
        OUTPUT,
        encoding="utf-8",
        xml_declaration=True,
    )

    file_size = OUTPUT.stat().st_size / 1024

    print("[OK] ASCII artwork embedded")
    print("[OK] YAML profile embedded")
    print("[OK] Terminal header rendered")
    print(f"[OK] Canvas size: {WIDTH} x {HEIGHT}")
    print(f"[OK] File size: {file_size:.2f} KB")
    print(f"[OK] SVG saved to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()