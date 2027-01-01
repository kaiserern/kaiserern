#!/usr/bin/env python3
"""Generate the profile status card (dark + light SVG) from live GitHub data.

Every number on the card comes from the GitHub API at build time. If the API
call fails the script exits non-zero instead of writing a stale or invented
number.

Usage:
    GITHUB_TOKEN=$(gh auth token) python3 scripts/build_status.py
"""

from __future__ import annotations

import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

LOGIN = "kaiserern"
FLAGSHIP = "Kaiser.charon"

GRAPHQL = "https://api.github.com/graphql"
REST = "https://api.github.com"

MONO = ("ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,"
        "'Liberation Mono',monospace")

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "stroke": "#2c3541",
        "name": "#e6edf3",
        "muted": "#9aa4af",
        "label": "#7d8590",
        "value": "#e6edf3",
        "accent": "#d29922",
    },
    "light": {
        "bg": "#ffffff",
        "stroke": "#cfd7de",
        "name": "#1f2328",
        "muted": "#57606a",
        "label": "#57606a",
        "value": "#1f2328",
        "accent": "#9a6700",
    },
}

W = 880
H = 160
PAD = 44
COL_X = (44, 246, 448, 650)


def token() -> str:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not tok:
        # local convenience: reuse the gh CLI session
        try:
            import subprocess
            tok = subprocess.check_output(["gh", "auth", "token"],
                                          text=True).strip()
        except Exception:
            tok = ""
    if not tok:
        sys.exit("GITHUB_TOKEN (or GH_TOKEN) is required")
    return tok


def api(url: str, tok: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(url, data=data)
    req.add_header("Authorization", f"bearer {tok}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "kaiserern-profile-card")
    if data:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def collect(tok: str) -> dict:
    user = api(f"{REST}/users/{LOGIN}", tok)
    repos = api(f"{REST}/users/{LOGIN}/repos?per_page=100&type=owner", tok)
    public = [r for r in repos if not r["private"]]

    q = """
    query($login:String!){ user(login:$login){ contributionsCollection{
      contributionCalendar{ totalContributions } } } }"""
    gql = api(GRAPHQL, tok, {"query": q, "variables": {"login": LOGIN}})
    contrib = gql["data"]["user"]["contributionsCollection"][
        "contributionCalendar"]["totalContributions"]

    flagship = next((r for r in public if r["name"] == FLAGSHIP), None)
    if flagship is None:
        sys.exit(f"{FLAGSHIP} not found among public repos")

    stars = sum(r["stargazers_count"] for r in public)
    forks = sum(r["forks_count"] for r in public)
    return {
        "name": (user.get("name") or LOGIN).upper(),
        "login": user["login"],
        "location": user.get("location") or "",
        "repos": len(public),
        "stars": stars,
        "forks": forks,
        "flagship": flagship["name"],
        "flagship_stars": flagship["stargazers_count"],
        "flagship_forks": flagship["forks_count"],
        "contrib": contrib,
        "languages": sorted(
            {r["language"] for r in public if r.get("language")}
        ),
    }


def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;"))


def nfmt(n: int) -> str:
    return f"{n:,}"


def build_svg(d: dict, t: dict) -> str:
    right_x = W - PAD
    cols = (
        ("PUBLIC REPOS", nfmt(d["repos"])),
        ("STARS", nfmt(d["stars"])),
        ("FORKS", nfmt(d["forks"])),
        ("CONTRIBUTIONS · 12 MO", nfmt(d["contrib"])),
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" '
        f'height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">',
        f'<title id="t">{nfmt(d["repos"])} public repos · '
        f'{nfmt(d["stars"])} stars · {nfmt(d["forks"])} forks · '
        f'{nfmt(d["contrib"])} contributions in the last 12 months — '
        f'live from the GitHub API, rebuilt daily</title>',
        f'<rect width="{W}" height="{H}" rx="8" fill="{t["bg"]}"/>',
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="7.5" '
        f'fill="none" stroke="{t["stroke"]}"/>',
        # live signal header
        f'<circle cx="{PAD + 5}" cy="29" r="3.4" fill="{t["accent"]}"/>',
        f'<text x="{PAD + 18}" y="33" font-family="{MONO}" font-size="10" '
        f'font-weight="600" letter-spacing="2" fill="{t["muted"]}">'
        f'LIVE FROM THE GITHUB API</text>',
        f'<text x="{right_x}" y="33" text-anchor="end" font-family="{MONO}" '
        f'font-size="10" letter-spacing="1.2" fill="{t["label"]}">'
        f'@{esc(d["login"])} · REBUILT DAILY</text>',
        f'<line x1="{PAD}" y1="50" x2="{right_x}" y2="50" '
        f'stroke="{t["stroke"]}"/>',
    ]

    for x, (label, value) in zip(COL_X, cols):
        parts.append(
            f'<text x="{x}" y="78" font-family="{MONO}" font-size="9.5" '
            f'letter-spacing="1.8" fill="{t["label"]}">{label}</text>'
        )
        parts.append(
            f'<text x="{x}" y="126" font-family="{MONO}" font-size="34" '
            f'font-weight="600" letter-spacing="-0.5" fill="{t["value"]}">'
            f'{esc(value)}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    tok = token()
    data = collect(tok)
    out = pathlib.Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        (out / f"status-{name}.svg").write_text(build_svg(data, theme))
    (out / "data.json").write_text(json.dumps(data, indent=2) + "\n")
    print(f"wrote status-dark.svg / status-light.svg · "
          f"{data['flagship']} {data['flagship_stars']}★ "
          f"{data['flagship_forks']} forks · {data['contrib']} contributions")


if __name__ == "__main__":
    main()
