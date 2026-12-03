#!/usr/bin/env python3
"""Generate self-hosted SVG cards for the GitHub profile README.

Only public GitHub API data is used. No third-party image service is needed.
"""
from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

USERNAME = os.environ.get("PROFILE_USERNAME", "RaForget")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS = Path("assets")
ASSETS.mkdir(exist_ok=True)

def fetch(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-stats"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = Request(f"https://api.github.com{path}", headers=headers)
    with urlopen(req, timeout=25) as response:
        return json.load(response)

def repositories():
    all_repos = []
    page = 1
    while True:
        batch = fetch(f"/users/{USERNAME}/repos?type=owner&per_page=100&page={page}")
        all_repos.extend(r for r in batch if not r.get("fork") and not r.get("private"))
        if len(batch) < 100:
            return all_repos
        page += 1

def shell(title, description):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 230" role="img" aria-label="{escape(title)}">
<defs>
  <linearGradient id="bg" x1="0" x2="1" y1="0" y2="1">
    <stop offset="0%" stop-color="#102638"/>
    <stop offset="100%" stop-color="#18374c"/>
  </linearGradient>
</defs>
<rect x="1" y="1" width="618" height="228" rx="20" fill="url(#bg)" stroke="#2b5267" stroke-width="2"/>
<circle cx="578" cy="10" r="112" fill="#2bb8a8" opacity=".07"/>
<circle cx="530" cy="208" r="100" fill="#5a80fa" opacity=".07"/>
<text x="30" y="43" fill="#f3f8fc" font-family="Arial, Helvetica, sans-serif" font-size="19" font-weight="700">{escape(title)}</text>
<text x="30" y="68" fill="#aac1d1" font-family="Arial, Helvetica, sans-serif" font-size="12">{escape(description)}</text>
<path d="M30 81 H590" stroke="#36566c" stroke-width="1"/>
'''
def close():
    return "</svg>\n"

def overview(repos, language_counts):
    featured = len({"Biblioteca", "TCC", "SolanaProject"} & {r["name"] for r in repos})
    metrics = [
        (str(len(repos)), "PUBLIC REPOSITORIES"),
        (str(featured), "FEATURED PROJECTS"),
        (str(len(language_counts)), "REPO LANGUAGES"),
    ]
    svg = shell("GitHub overview", "Public activity  •  refreshed daily")
    for i, (value, label) in enumerate(metrics):
        x = 30 + i * 198
        svg += f'<text x="{x}" y="150" font-family="Arial, Helvetica, sans-serif" font-size="42" font-weight="700" fill="#67e4ce">{escape(value)}</text>\n'
        svg += f'<text x="{x}" y="173" font-family="Arial, Helvetica, sans-serif" font-size="11" font-weight="700" fill="#d6e4ec">{escape(label)}</text>\n'
    svg += f'<text x="30" y="208" font-family="Arial, Helvetica, sans-serif" font-size="11" fill="#90afc0">github.com/{escape(USERNAME)}</text>\n'
    return svg + close()

def languages(language_counts):
    total = sum(language_counts.values())
    svg = shell("Repository languages", "Primary language of each public repository")
    colors = {"Lex": "#C39DF3", "Vue": "#5bd9a7", "TypeScript": "#65a5ff", "Python": "#ffd16e",
              "JavaScript": "#eed978", "C": "#94ace2", "HTML": "#e9a17e"}
    for i, (name, count) in enumerate(language_counts.most_common(4)):
        y = 111 + i * 29
        n = escape(str(name))
        value = min(float(count) / max(total, 1), 1)
        svg += f'<text x="30" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="13" fill="#e1edf5">{n}</text>\n'
        svg += f'<rect x="170" y="{y-11}" rx="5" width="355" height="11" fill="#315165"/>\n'
        svg += f'<rect x="170" y="{y-11}" rx="5" width="{max(7,round(355*value))}" height="11" fill="{colors.get(name,"#66cfbe")}"/>\n'
        svg += f'<text x="568" y="{y}" text-anchor="end" font-family="Arial, Helvetica, sans-serif" font-size="12" font-weight="700" fill="#d6e4ec">{count}</text>\n'
    svg += '<text x="30" y="219" font-family="Arial, Helvetica, sans-serif" font-size="10" fill="#90afc0">Distribution by repository, not lines of code</text>\n'
    return svg + close()

def main():
    repos = repositories()
    counts = Counter(r["language"] for r in repos if r.get("language"))
    (ASSETS / "github-overview.svg").write_text(overview(repos, counts), encoding="utf-8")
    (ASSETS / "repository-languages.svg").write_text(languages(counts), encoding="utf-8")
    print(f"Generated cards: {len(repos)} public repositories, {len(counts)} languages")

if __name__ == "__main__":
    main()
