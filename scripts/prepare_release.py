"""Set verified GitHub metadata before the first public release."""

import argparse
import json
from pathlib import Path
import re


def github_login(value):
    if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,37}[a-zA-Z0-9])?", value):
        raise argparse.ArgumentTypeError("Expected a GitHub user or organization name")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner", type=github_login)
    parser.add_argument("maintainer", type=github_login)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    manifest = root / "custom_components/brewtools_cloud/manifest.json"
    values = json.loads(manifest.read_text(encoding="utf-8"))
    repository = f"https://github.com/{args.owner}/ha-brewtools-cloud"
    values.update(
        codeowners=[f"@{args.maintainer}"], documentation=repository,
        issue_tracker=f"{repository}/issues",
    )
    first = ("domain", "name")
    ordered = {key: values[key] for key in (*first, *sorted(values.keys() - set(first)))}
    manifest.write_text(json.dumps(ordered, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

