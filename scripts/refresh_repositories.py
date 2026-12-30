import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote

OWNER = "DrMo-Bhadmus"
FEATURED = {"Ophir-Department-Contract", "Random-select-code-with-Python.", "MyPortfolio2025", OWNER}

def cell(value):
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "&#124;").replace("\n", " ").replace("\r", " ").replace("[", "&#91;").replace("]", "&#93;").replace("`", "&#96;")

def repositories():
    page = 1
    while True:
        url = f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}"
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-index"}
        if os.environ.get("GH_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
        with urlopen(Request(url, headers=headers), timeout=30) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Unexpected repository response")
        yield from batch
        if len(batch) < 100:
            break
        page += 1

def main():
    repos = [r for r in repositories() if r.get("private") is False and r.get("visibility", "public") == "public" and r["owner"]["login"].lower() == OWNER.lower() and r["name"] not in FEATURED]
    lines = ["| Repository | Description | Language | Stars | Forks |", "| --- | --- | --- | ---: | ---: |"]
    for r in sorted(repos, key=lambda r: r["name"].casefold()):
        name = r["name"]
        link = f"https://github.com/{OWNER}/{quote(name, safe='')}"
        lines.append(f"| [{cell(name)}]({link}) | {cell(r.get('description') or 'No description provided')} | {cell(r.get('language') or '—')} | {r['stargazers_count']} | {r['forks_count']} |")
    path = Path("README.md")
    original = path.read_text(encoding="utf-8")
    pattern = r"(?<=<!-- repositories:start -->)\n.*?\n(?=<!-- repositories:end -->)"
    updated, count = re.subn(pattern, lambda _: "\n" + "\n".join(lines) + "\n", original, flags=re.S)
    if count != 1:
        raise ValueError("Expected exactly one repository index")
    if updated != original:
        path.write_text(updated, encoding="utf-8")

if __name__ == "__main__":
    main()
