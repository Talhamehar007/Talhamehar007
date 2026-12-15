#!/usr/bin/env python3
"""Generate crisp dual-theme (dark & light) SVG assets for github.com/Talhamehar007."""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
LOGIN = "Talhamehar007"
DEFAULT_CONTRIBUTIONS = 2520
DEFAULT_REPOS = 44


def fetch_github_stats(login: str, token: str) -> tuple[int, int]:
    """Fetch live 12-month contribution total and public repo count via GitHub GraphQL."""
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(privacy: PUBLIC) { totalCount }
        contributionsCollection {
          contributionCalendar { totalContributions }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{login}-profile-updater",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    user = data["data"]["user"]
    contribs = int(user["contributionsCollection"]["contributionCalendar"]["totalContributions"])
    repos = int(user["repositories"]["totalCount"])
    return contribs, repos

THEMES = {
    "dark": {
        "canvas": "#0d1117",
        "card": "#131922",
        "card_alt": "#161d27",
        "border": "#2a3340",
        "border_soft": "#212936",
        "ink": "#f0f3f7",
        "sub": "#98a4b5",
        "muted": "#727e8f",
        "accent": "#e8b46a",
        "accent_soft": "rgba(232,180,106,0.14)",
        "accent_border": "rgba(232,180,106,0.36)",
        "ok": "#3fb950",
        "pill_bg": "#1b2330",
        "pill_border": "#2d3746",
        "pill_text": "#cdd5e0",
        "grid": "#242e3d",
        "motif": "#e8b46a",
    },
    "light": {
        "canvas": "#ffffff",
        "card": "#f8f9fb",
        "card_alt": "#ffffff",
        "border": "#d0d7de",
        "border_soft": "#e3e8ee",
        "ink": "#1f2328",
        "sub": "#57606a",
        "muted": "#6e7781",
        "accent": "#9a6700",
        "accent_soft": "rgba(154,103,0,0.09)",
        "accent_border": "rgba(154,103,0,0.28)",
        "ok": "#1a7f37",
        "pill_bg": "#eef2f6",
        "pill_border": "#d6dde5",
        "pill_text": "#24292f",
        "grid": "#dde3ea",
        "motif": "#9a6700",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
FONT_MONO = "'SFMono-Regular', ui-monospace, Consolas, 'Liberation Mono', Menlo, monospace"


def render_hero(mode: str, contributions: int = DEFAULT_CONTRIBUTIONS, public_repos: int = DEFAULT_REPOS) -> str:
    t = THEMES[mode]
    contrib_str = f"{contributions:,}"
    repos_str = f"{public_repos:,}"
    contrib_label_x = 34 + max(48, len(contrib_str) * 10.6 + 4)
    repos_label_x = 254 + max(24, len(repos_str) * 10.6 + 6)
    # Subtle dot matrix on right side
    dots = []
    for row in range(6):
        for col in range(10):
            x = 640 + col * 20
            y = 34 + row * 20
            op = 0.08 + 0.16 * (col / 9.0) * (1.0 - abs(row - 2.5) / 3.5)
            dots.append(f'<circle cx="{x}" cy="{y}" r="1.4" fill="{t["grid"]}" opacity="{op:.2f}"/>')

    # Minimal geometric silicon / terminal lattice emblem (right side)
    motif = f"""
    <g transform="translate(692, 46)" fill="none" stroke="{t['motif']}" stroke-linecap="round" stroke-linejoin="round">
      <rect x="24" y="24" width="76" height="76" rx="14" stroke-width="1.6" opacity="0.55"/>
      <rect x="40" y="40" width="44" height="44" rx="8" stroke-width="1.3" opacity="0.85"/>
      <rect x="54" y="54" width="16" height="16" rx="3" fill="{t['motif']}" fill-opacity="0.22" stroke-width="1.2"/>
      <!-- Precision pins -->
      <path d="M44 10v14 M62 10v14 M80 10v14 M44 100v14 M62 100v14 M80 100v14" stroke-width="1.4" opacity="0.45"/>
      <path d="M10 44h14 M10 62h14 M10 80h14 M100 44h14 M100 62h14 M100 80h14" stroke-width="1.4" opacity="0.45"/>
    </g>
    """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="238" viewBox="0 0 860 238" role="img" aria-label="Abu Talha — Systems and Local-First Software Engineer">
  <defs>
    <linearGradient id="bg-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['card']}"/>
      <stop offset="100%" stop-color="{t['card_alt']}"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="858" height="236" rx="14" fill="url(#bg-{mode})" stroke="{t['border']}" stroke-width="1.2"/>
  {''.join(dots)}
  {motif}

  <!-- Status indicator -->
  <circle cx="38" cy="40" r="4.2" fill="{t['ok']}"/>
  <text x="51" y="44" font-family="{FONT_MONO}" font-size="11.5" fill="{t['sub']}">London, UK  ·  Local-first software &amp; Apple Silicon engineering</text>

  <!-- Primary Display Name -->
  <text x="34" y="92" font-family="{FONT_SANS}" font-size="34" font-weight="700" letter-spacing="-0.8" fill="{t['ink']}">Abu Talha</text>
  <text x="202" y="92" font-family="{FONT_MONO}" font-size="14" font-weight="500" fill="{t['accent']}">@Talhamehar007</text>

  <!-- Crisp Value Proposition -->
  <text x="34" y="124" font-family="{FONT_SANS}" font-size="14.5" fill="{t['sub']}">Self-taught developer building fast native Rust &amp; C/C++ tools, Apple Silicon</text>
  <text x="34" y="145" font-family="{FONT_SANS}" font-size="14.5" fill="{t['sub']}">ML/media pipelines, and privacy-conscious self-hosted workflows.</text>

  <!-- Hairline divider -->
  <line x1="34" y1="173" x2="826" y2="173" stroke="{t['border_soft']}" stroke-width="1"/>

  <!-- Bottom verified telemetry bar -->
  <g font-family="{FONT_SANS}">
    <text x="34" y="200" font-size="17" font-weight="700" fill="{t['ink']}">{contrib_str}</text>
    <text x="{contrib_label_x:.1f}" y="199" font-size="12" fill="{t['muted']}">contributions (12 mo)</text>

    <line x1="234" y1="184" x2="234" y2="210" stroke="{t['border_soft']}" stroke-width="1"/>
    <text x="254" y="200" font-size="17" font-weight="700" fill="{t['ink']}">{repos_str}</text>
    <text x="{repos_label_x:.1f}" y="199" font-size="12" fill="{t['muted']}">public repositories</text>

    <line x1="418" y1="184" x2="418" y2="210" stroke="{t['border_soft']}" stroke-width="1"/>
    <text x="438" y="199" font-family="{FONT_MONO}" font-size="12" fill="{t['sub']}">Rust  ·  Python  ·  C / C++  ·  TypeScript  ·  Metal</text>
  </g>
</svg>
"""


PROJECTS = [
    {
        "slug": "dog",
        "title": "dog",
        "badge": "Original",
        "desc1": "Lightweight native Rust GUI source code viewer",
        "desc2": "and editor — cat is for CLI, dog is for GUI.",
        "lang": "Rust",
        "lang_color": "#dea584",
        "tags": ["egui", "syntect", "macOS"],
    },
    {
        "slug": "gpufetch",
        "title": "gpufetch",
        "badge": "Apple Silicon",
        "desc1": "Native macOS Metal + IOKit GPU detection for",
        "desc2": "M1–M5 Apple Silicon with CLI & build fixes.",
        "lang": "C++",
        "lang_color": "#f34b7d",
        "tags": ["Metal", "IOKit", "CLI"],
    },
    {
        "slug": "immich-experimental",
        "title": "immich-experimental",
        "badge": "Media & ML",
        "desc1": "Apple Silicon native ML, multi-frame video AI,",
        "desc2": "and custom HLS streaming experiments for Immich.",
        "lang": "TypeScript",
        "lang_color": "#3178c6",
        "tags": ["CoreML", "VideoToolbox", "HLS"],
    },
    {
        "slug": "fetch-logos",
        "title": "fetch-logos",
        "badge": "Fastfetch",
        "desc1": "macOS Apple Silicon & Intel logo support, Apple",
        "desc2": "pixelmark, auto-scaled layouts & animations.",
        "lang": "Python",
        "lang_color": "#3572a5",
        "tags": ["Fastfetch", "macOS", "Terminal"],
    },
    {
        "slug": "screen-capture",
        "title": "screen-capture",
        "badge": "Local AI",
        "desc1": "Low-overhead native screen capture utility",
        "desc2": "engineered for local-first AI workflows.",
        "lang": "Rust",
        "lang_color": "#dea584",
        "tags": ["Rust", "Privacy", "Automation"],
    },
    {
        "slug": "abutalha-site",
        "title": "abutalha.co.uk",
        "badge": "Web",
        "desc1": "Personal website and living portfolio showcasing",
        "desc2": "projects, software tools, and experiments.",
        "lang": "React",
        "lang_color": "#61dafb",
        "tags": ["React", "Tailwind", "MUI"],
    },
]


def render_card(proj: dict, mode: str) -> str:
    t = THEMES[mode]
    # Render compact tags on bottom-right
    tag_svg = []
    tx = 400
    for tag in reversed(proj["tags"]):
        tw = len(tag) * 6.6 + 16
        tx -= tw
        tag_svg.append(
            f'<rect x="{tx:.1f}" y="106" width="{tw:.1f}" height="21" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>'
            f'<text x="{tx + tw / 2:.1f}" y="120" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" fill="{t["pill_text"]}">{escape(tag)}</text>'
        )
        tx -= 6

    badge_w = len(proj["badge"]) * 6.6 + 16
    badge_x = 400 - badge_w

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="146" viewBox="0 0 420 146" role="img" aria-label="{escape(proj['title'])} — {escape(proj['desc1'])}">
  <rect x="1" y="1" width="418" height="144" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.15"/>

  <!-- Repo icon + Title -->
  <g transform="translate(20, 22)" fill="none" stroke="{t['sub']}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">
    <path d="M2 2.5A1.5 1.5 0 0 1 3.5 1h9A1.5 1.5 0 0 1 14 2.5v11a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 2 13.5v-11Z"/>
    <path d="M5 1v14 M8 5h3.5 M8 8h2.5"/>
  </g>
  <text x="43" y="34" font-family="{FONT_SANS}" font-size="15.5" font-weight="650" letter-spacing="-0.2" fill="{t['ink']}">{escape(proj['title'])}</text>

  <!-- Subtle category badge -->
  <rect x="{badge_x:.1f}" y="19" width="{badge_w:.1f}" height="20" rx="10" fill="{t['accent_soft']}" stroke="{t['accent_border']}" stroke-width="0.9"/>
  <text x="{badge_x + badge_w / 2:.1f}" y="32.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t['accent']}">{escape(proj['badge'])}</text>

  <!-- 2-line description -->
  <text x="20" y="65" font-family="{FONT_SANS}" font-size="12.8" fill="{t['sub']}">{escape(proj['desc1'])}</text>
  <text x="20" y="83" font-family="{FONT_SANS}" font-size="12.8" fill="{t['sub']}">{escape(proj['desc2'])}</text>

  <!-- Bottom language dot & tags -->
  <circle cx="25" cy="116.5" r="4.8" fill="{proj['lang_color']}"/>
  <text x="36" y="120.5" font-family="{FONT_SANS}" font-size="12" font-weight="500" fill="{t['ink']}">{escape(proj['lang'])}</text>
  {''.join(tag_svg)}
</svg>
"""


STACK_COLS = [
    ("Systems & Native", "#dea584", ["Rust", "C / C++", "Metal & IOKit", "egui / syntect", "POSIX & Shell"]),
    ("Apple Silicon & AI", "#e8b46a", ["Python", "CoreML / MPS", "VideoToolbox", "Local LLMs", "FFmpeg / CV"]),
    ("Web & 3D UI", "#3178c6", ["TypeScript", "React", "Three.js / WebGL2", "Tailwind CSS", "HTML5 / SVG"]),
    ("Infra & Self-Hosting", "#3fb950", ["Linux", "Docker / Colima", "Immich / Gitea", "Networking / SSH", "Git & CI"]),
]


def render_stack(mode: str) -> str:
    t = THEMES[mode]
    col_w = 205
    parts = []
    for i, (title, dot_col, items) in enumerate(STACK_COLS):
        x0 = 20 + i * col_w
        if i > 0:
            parts.append(f'<line x1="{x0 - 8}" y1="22" x2="{x0 - 8}" y2="196" stroke="{t["border_soft"]}" stroke-width="1"/>')
        parts.append(f'<circle cx="{x0 + 6}" cy="34" r="4" fill="{dot_col}"/>')
        parts.append(f'<text x="{x0 + 17}" y="38" font-family="{FONT_SANS}" font-size="13" font-weight="650" fill="{t["ink"]}">{escape(title)}</text>')
        for j, item in enumerate(items):
            y = 54 + j * 28
            parts.append(
                f'<rect x="{x0}" y="{y}" width="{col_w - 22}" height="22" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>'
                f'<text x="{x0 + 10}" y="{y + 14.5}" font-family="{FONT_MONO}" font-size="11.2" fill="{t["pill_text"]}">{escape(item)}</text>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="216" viewBox="0 0 860 216" role="img" aria-label="Technical Stack — Systems, Apple Silicon AI, Web and 3D UI, Infrastructure">
  <rect x="1" y="1" width="858" height="214" rx="14" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.2"/>
  {''.join(parts)}
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate dual-theme profile SVG assets.")
    parser.add_argument("--fetch", action="store_true", help="Fetch live stats from GitHub GraphQL using GITHUB_TOKEN")
    parser.add_argument("--contributions", type=int, default=DEFAULT_CONTRIBUTIONS)
    parser.add_argument("--repos", type=int, default=DEFAULT_REPOS)
    args = parser.parse_args()

    contributions, repos = args.contributions, args.repos
    if args.fetch:
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if not token:
            raise SystemExit("GITHUB_TOKEN is required when --fetch is set")
        contributions, repos = fetch_github_stats(LOGIN, token)
        print(f"Fetched live GitHub stats for {LOGIN}: {contributions:,} contributions, {repos} public repos")

    for mode in ("dark", "light"):
        (ASSETS / f"hero-{mode}.svg").write_text(render_hero(mode, contributions, repos), encoding="utf-8")
        (ASSETS / f"stack-{mode}.svg").write_text(render_stack(mode), encoding="utf-8")
        for p in PROJECTS:
            (ASSETS / f"card-{p['slug']}-{mode}.svg").write_text(render_card(p, mode), encoding="utf-8")
    print(f"Generated {len(list(ASSETS.glob('*.svg')))} dual-theme SVG assets in {ASSETS}")


if __name__ == "__main__":
    main()
