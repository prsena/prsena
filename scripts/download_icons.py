"""
Download technology logos.
"""

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import xml.etree.ElementTree as ET

import yaml


ROOT = Path(__file__).resolve().parents[1]

CONFIG = ROOT / "assets" / "terminal" / "tech-stack.yaml"
ICON_DIR = ROOT / "assets" / "icons"

DEVICON_VERSION = "v2.18.0"

DEVICON_BASE_URL = (
    "https://raw.githubusercontent.com/"
    f"devicons/devicon/{DEVICON_VERSION}/icons"
)

TIMEOUT = 20

SVG_NAMESPACE = "http://www.w3.org/2000/svg"

ICON_OVERRIDES = {}


def load_technologies() -> list[dict[str, str]]:
    """
    Load technologies from the YAML configuration.
    """

    if not CONFIG.exists():
        raise FileNotFoundError(
            f"Configuration not found: {CONFIG}"
        )

    with CONFIG.open(encoding="utf-8") as file:
        data = yaml.safe_load(file)

    technologies = []

    for category in data["categories"]:
        technologies.extend(category["technologies"])

    return technologies


def get_icon_url(icon: str) -> str | None:
    """
    Resolve the download URL for a technology icon.
    """

    if icon in ICON_OVERRIDES:
        return ICON_OVERRIDES[icon]

    return (
        f"{DEVICON_BASE_URL}/"
        f"{icon}/{icon}-original.svg"
    )


def validate_svg(content: bytes) -> bool:
    """
    Check whether the downloaded content is a valid SVG.
    """

    try:
        root = ET.fromstring(content)
        return root.tag == f"{{{SVG_NAMESPACE}}}svg"

    except ET.ParseError:
        return False


def download_icon(icon: str, url: str) -> bool:
    """
    Download and validate a technology logo.
    """

    destination = ICON_DIR / f"{icon}.svg"

    try:
        request = Request(
            url,
            headers={"User-Agent": "prsena-toolkit"}
        )

        with urlopen(request, timeout=TIMEOUT) as response:
            content = response.read()

        if not validate_svg(content):
            print(f"[INVALID] {icon}: Invalid SVG")
            return False

        destination.write_bytes(content)

        print(f"[DOWNLOADED] {icon}.svg")
        return True

    except HTTPError as error:
        print(f"[FAILED] {icon}: HTTP {error.code}")

    except URLError as error:
        print(f"[FAILED] {icon}: {error.reason}")

    return False

    
def main() -> None:
    ICON_DIR.mkdir(parents=True, exist_ok=True)

    technologies = load_technologies()

    technologies.extend([
        {"name": "LinkedIn", "icon": "linkedin"},
        {"name": "GitHub", "icon": "github"},
    ])

    downloaded = 0
    pending = 0
    failed = 0

    print(f"Technologies found: {len(technologies)}\n")

    for technology in technologies:
        name = technology["name"]
        icon = technology["icon"]

        url = get_icon_url(icon)

        if url is None:
            print(f"[PENDING] {name}")
            pending += 1
            continue

        if download_icon(icon, url):
            downloaded += 1
        else:
            failed += 1

    print("\nDownload summary")
    print("-" * 30)
    print(f"Total:      {len(technologies)}")
    print(f"Downloaded: {downloaded}")
    print(f"Pending:    {pending}")
    print(f"Failed:     {failed}")


if __name__ == "__main__":
    main()