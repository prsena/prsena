"""
Fetch GitHub statistics for the terminal profile.
"""

import json
import os
import ssl
import certifi

from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "assets" / "stats" / "github-stats.json"

USERNAME = "prsena"
API_URL = "https://api.github.com"

TIMEOUT = 30

SSL_CONTEXT = ssl.create_default_context(
    cafile=certifi.where()
)

EXCLUDED_LANGUAGE_REPOSITORIES = {
    USERNAME,
}

GRAPHQL_URL = "https://api.github.com/graphql"


def github_request(endpoint: str) -> dict | list:
    """
    Send a GET request to the GitHub REST API.
    """

    url = f"{API_URL}/{endpoint.lstrip('/')}"

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "prsena-terminal-profile",
    }

    token = os.getenv("GITHUB_TOKEN")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(url, headers=headers)

    try:
        with urlopen(
            request,
            timeout=TIMEOUT,
            context=SSL_CONTEXT,
        ) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        raise RuntimeError(
            f"GitHub API returned HTTP {error.code}: "
            f"{error.reason}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            f"Unable to connect to GitHub: {error.reason}"
        ) from error


def github_graphql_request(query: str, variables: dict) -> dict:
    """
    Send an authenticated GitHub GraphQL request.
    """

    token = os.getenv("GITHUB_TOKEN")

    if not token:
        raise RuntimeError(
            "GITHUB_TOKEN environment variable is missing."
        )

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/vnd.github+json",
        "User-Agent": "prsena-terminal-profile",
    }

    payload = json.dumps({
        "query": query,
        "variables": variables,
    }).encode("utf-8")

    request = Request(
        GRAPHQL_URL,
        data=payload,
        headers=headers,
        method="POST",
    )

    try:
        with urlopen(
            request,
            timeout=TIMEOUT,
            context=SSL_CONTEXT,
        ) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

    except HTTPError as error:
        raise RuntimeError(
            f"GraphQL API returned HTTP {error.code}: "
            f"{error.reason}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            f"Unable to connect to GraphQL: {error.reason}"
        ) from error

    if result.get("errors"):
        messages = [
            error["message"]
            for error in result["errors"]
        ]

        raise RuntimeError(
            "GraphQL errors: " + "; ".join(messages)
        )

    return result["data"]


def fetch_repositories() -> list[dict]:
    """
    Retrieve all public repositories owned by the user.
    """

    repositories = []
    page = 1

    while True:
        batch = github_request(
            f"users/{USERNAME}/repos"
            f"?type=owner&per_page=100&page={page}"
        )

        if not batch:
            break

        repositories.extend(batch)

        if len(batch) < 100:
            break

        page += 1

    return repositories


def filter_repositories(repositories: list[dict]) -> list[dict]:
    """
    Exclude forked repositories.
    """

    return [
        repository
        for repository in repositories
        if not repository["fork"]
    ]


def calculate_total_stars(repositories: list[dict]) -> int:
    """
    Calculate total stars across repositories.
    """

    return sum(
        repository["stargazers_count"]
        for repository in repositories
    )


def fetch_repository_languages(repository: dict) -> dict[str, int]:
    """
    Retrieve language byte counts for a repository.
    """

    full_name = repository["full_name"]

    return github_request(
        f"repos/{full_name}/languages"
    )


def aggregate_languages(repositories: list[dict]) -> dict[str, int]:
    """
    Combine language byte counts across repositories.
    """

    totals = {}

    for repository in repositories:
        name = repository["name"]

        if name in EXCLUDED_LANGUAGE_REPOSITORIES:
            print(f"Skipping language analysis: {name}")
            continue

        print(f"Analysing languages: {name}")

        languages = fetch_repository_languages(repository)

        for language, byte_count in languages.items():
            totals[language] = (
                totals.get(language, 0) + byte_count
            )

    return totals


def calculate_language_percentages(language_totals: dict[str, int]) -> list[dict]:
    """
    Convert language byte counts into percentages.
    """

    total_bytes = sum(language_totals.values())

    if total_bytes == 0:
        return []

    languages = [
        {
            "name": language,
            "bytes": byte_count,
            "percentage": round(
                byte_count / total_bytes * 100,
                2,
            ),
        }
        for language, byte_count in language_totals.items()
    ]

    return sorted(
        languages,
        key=lambda language: language["bytes"],
        reverse=True,
    )


def fetch_contribution_stats() -> dict[str, int]:
    """
    Retrieve GitHub contribution statistics.
    """

    query = """
    query ($username: String!) {
        user(login: $username) {
            pullRequests {
                totalCount
            }

            issues {
                totalCount
            }

            contributionsCollection {
                totalCommitContributions
                totalRepositoriesWithContributedCommits
            }
        }
    }
    """

    data = github_graphql_request(
        query,
        {"username": USERNAME},
    )

    user = data["user"]
    contributions = user["contributionsCollection"]

    return {
        "commits": contributions[
            "totalCommitContributions"
        ],
        "pull_requests": user["pullRequests"][
            "totalCount"
        ],
        "issues": user["issues"]["totalCount"],
        "contributed_to": contributions[
            "totalRepositoriesWithContributedCommits"
        ],
    }


def build_statistics(total_stars: int, contributions: dict[str, int], languages: list[dict]) -> dict:
    """
    Build the structured GitHub statistics payload.
    """

    return {
        "username": USERNAME,
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat(timespec="seconds"),
        "activity": {
            "stars": total_stars,
            "commits": contributions["commits"],
            "pull_requests": contributions["pull_requests"],
            "issues": contributions["issues"],
            "contributed_to": contributions["contributed_to"],
        },
        "languages": languages,
    }


def save_statistics(statistics: dict) -> None:
    """
    Save GitHub statistics to a local JSON file.
    """

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT.write_text(
        json.dumps(
            statistics,
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    print(f"Output: {OUTPUT.relative_to(ROOT)}")


def main() -> None:
    """
    Retrieve and save GitHub account statistics.
    """

    print("Connecting to GitHub...")

    profile = github_request(f"users/{USERNAME}")

    print("Connection successful!")
    print(f"Username: {profile['login']}")

    repositories = fetch_repositories()
    original_repositories = filter_repositories(repositories)

    total_stars = calculate_total_stars(original_repositories)

    print("\nRepository statistics")
    print("---------------------")
    print(f"Public repositories: {len(repositories)}")
    print(f"Original repositories: {len(original_repositories)}")
    print(f"Forked repositories: "
          f"{len(repositories) - len(original_repositories)}")
    print(f"Total stars: {total_stars}")

    print("\nOriginal repositories")
    print("---------------------")

    for repository in original_repositories:
        print(
            f"{repository['name']}: "
            f"{repository['stargazers_count']} stars"
        )

    print("\nRetrieving language data")
    print("------------------------")

    language_totals = aggregate_languages(
        original_repositories
    )

    languages = calculate_language_percentages(
        language_totals
    )

    print("\nLanguage distribution")
    print("---------------------")

    for language in languages:
        print(
            f"{language['name']}: "
            f"{language['percentage']:.2f}% "
            f"({language['bytes']:,} bytes)"
        )

    print("\nRetrieving contribution statistics")
    print("----------------------------------")

    contributions = fetch_contribution_stats()

    print("\nContribution statistics")
    print("-----------------------")
    print(f"Commits (last year): {contributions['commits']}")
    print(f"Total pull requests: {contributions['pull_requests']}")
    print(f"Total issues: {contributions['issues']}")
    print(f"Contributed to (last year): "
          f"{contributions['contributed_to']}")

    print("\nSaving statistics")
    print("-----------------")

    statistics = build_statistics(
        total_stars,
        contributions,
        languages,
    )

    save_statistics(statistics)

    print("Statistics saved successfully!")


if __name__ == "__main__":
    main()