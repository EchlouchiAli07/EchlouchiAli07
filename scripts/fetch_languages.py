"""Collect the languages of my own repositories into data/languages.json.

Needs a token that can read private repos too (env STATS_TOKEN or GH_TOKEN):
the default GITHUB_TOKEN of Actions only sees this repository. Without a token
the script leaves the existing JSON untouched, so the card keeps its last data.

Only repository *names* are read, never written out: the JSON holds totals only.
"""
import json
import math
import os
import sys

import requests

USERNAME = "EchlouchiAli07"
OUTPUT_PATH = os.path.join("data", "languages.json")

# Markup, styles, notebooks and build/tooling files are not "languages I write".
IGNORED = {
    "HTML", "CSS", "SCSS", "Jupyter Notebook", "CMake", "Batchfile", "PowerShell",
    "Dockerfile", "Handlebars", "Makefile", "Shell", "Procfile",
    # Platform folders that Flutter generates (ios/, android/, windows/, linux/).
    "C++", "C", "Swift", "Kotlin", "Objective-C",
}


def main():
    token = os.environ.get("STATS_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("No STATS_TOKEN/GH_TOKEN: keeping the existing languages.json")
        return
    s = requests.Session()
    s.headers.update({"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})

    repos = []
    page = 1
    while True:
        r = s.get("https://api.github.com/user/repos",
                  params={"affiliation": "owner", "per_page": 100, "page": page})
        r.raise_for_status()
        batch = r.json()
        repos += [x for x in batch if not x["fork"] and x["owner"]["login"] == USERNAME]
        if len(batch) < 100:
            break
        page += 1

    # sqrt of the bytes per repository: one huge repo does not hide all the others.
    weights = {}
    for repo in repos:
        langs = s.get(repo["languages_url"]).json()
        for lang, size in langs.items():
            if lang not in IGNORED and size > 0:
                weights[lang] = weights.get(lang, 0) + math.sqrt(size)

    total = sum(weights.values()) or 1
    out = {
        "repos": len(repos),
        "languages": [
            {"name": k, "share": round(v / total, 4)}
            for k, v in sorted(weights.items(), key=lambda kv: -kv[1])
        ],
    }
    os.makedirs("data", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"{OUTPUT_PATH}: {len(repos)} repos, {len(weights)} languages")


if __name__ == "__main__":
    sys.exit(main())
