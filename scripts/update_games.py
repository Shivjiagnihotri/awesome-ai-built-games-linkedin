#!/usr/bin/env python3
"""
Keyless automated discovery, verification, deduplication, and README updater
for Awesome AI-Built Games Shared on LinkedIn.

Uses the free `ddgs` (DuckDuckGo Search) package with polite delays plus
Google News RSS feed fallback—requiring zero API keys or GitHub Secrets.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("update_games")

REPO_ROOT = Path(__file__).resolve().parent.parent
GAMES_JSON_PATH = REPO_ROOT / "data" / "games.json"
README_PATH = REPO_ROOT / "README.md"

TABLE_START_MARKER = "<!-- GAMES_TABLE_START -->"
TABLE_END_MARKER = "<!-- GAMES_TABLE_END -->"

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

DEFAULT_DELAY_SECONDS = float(os.getenv("SEARCH_DELAY_SECONDS", "5"))
DDGS_BACKENDS = ("auto", "yahoo", "duckduckgo")

DEFAULT_QUERIES = [
    'site:linkedin.com/posts "built a game" AI',
    'site:linkedin.com/posts "vibe coded" game',
    'site:linkedin.com/posts ("vercel.app" OR "netlify.app") game',
    'site:linkedin.com/posts ("onrender.com" OR "fly.dev" OR "railway.app") game',
    'site:linkedin.com/posts ("pages.dev" OR "web.app" OR "surge.sh" OR "workers.dev") game',
    'site:linkedin.com/posts ("replit.app" OR "lovable.app" OR "glitch.me" OR "hf.space") game',
    'site:linkedin.com/posts ("github.io" OR "itch.io") game AI',
    'site:linkedin.com/posts "built a" game (claude OR cursor OR v0 OR lovable OR replit OR gemini OR chatgpt)',
    'site:linkedin.com/pulse "built a game" AI',
]

BLOCKED_DOMAINS = {
    "linkedin.com",
    "licdn.com",
    "lnkd.in",
    "youtube.com",
    "youtu.be",
    "twitter.com",
    "x.com",
    "instagram.com",
    "facebook.com",
    "fb.com",
    "tiktok.com",
    "medium.com",
    "substack.com",
    "reddit.com",
    "discord.gg",
    "discord.com",
    "t.me",
    "wikipedia.org",
    "google.com",
    "news.google.com",
    "apple.com",
    "play.google.com",
    "apps.apple.com",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "w3.org",
    "schema.org",
    "github.com",
    "gist.github.com",
    "npmjs.com",
    "pypi.org",
    "openai.com",
    "anthropic.com",
    "claude.ai",
    "chatgpt.com",
    "cursor.com",
    "v0.dev",
    "lovable.dev",
    "replit.com",
    "vercel.com",
    "netlify.com",
    "render.com",
    "luma.com",
    "postimg.cc",
    "creativecommons.org",
    "stripe.com",
    "microsoft.com",
    "claude.com",
    "v0.app",
    "huggingface.co",
    "cron-job.org",
    "roblox.com",
    "even3.com.br",
    "aakashg.com",
}

GAME_SIGNAL_KEYWORDS = (
    "game",
    "play",
    "arcade",
    "puzzle",
    "quiz",
    "chess",
    "snake",
    "ludo",
    "shooter",
    "trivia",
    "maze",
    "quest",
    "plague",
    "craft",
    "sim",
    "rpg",
    "roguelike",
    "tetris",
    "wordle",
    "dle",
)

PREFERRED_GAME_HOST_SUFFIXES = (
    ".vercel.app",
    ".netlify.app",
    ".github.io",
    ".onrender.com",
    ".pages.dev",
    ".claudepages.dev",
    ".chatgpt.site",
    ".replit.app",
    ".repl.co",
    ".lovable.app",
    ".bolt.new",
    ".itch.io",
    ".fly.dev",
    ".railway.app",
    ".up.railway.app",
    ".web.app",
    ".firebaseapp.com",
    ".streamlit.app",
    ".hf.space",
    ".glitch.me",
    ".surge.sh",
    ".workers.dev",
    ".deno.dev",
    ".herokuapp.com",
    ".koyeb.app",
    ".zeabur.app",
    ".pythonanywhere.com",
    ".val.run",
    ".codesandbox.io",
    ".stackblitz.com",
)

NON_GAME_PATH_SEGMENTS = (
    "/blog/",
    "/blog",
    "/article/",
    "/articles/",
    "/news/",
    "/press/",
    "/workshop",
    "-workshop",
    "/courses/",
    "/docs/",
    "/pricing",
    "/login",
    "/signin",
    "/signup",
    "/auth/",
    "/privacy",
    "/terms",
    "/careers",
    "/about",
    "/__ravix/",
)

BLOCKED_EXTENSIONS = (
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".svg",
    ".webp",
    ".ico",
    ".pdf",
    ".mp4",
    ".mov",
    ".webm",
    ".mp3",
    ".wav",
    ".css",
    ".js",
    ".mjs",
    ".json",
    ".xml",
    ".zip",
    ".tar",
    ".gz",
)

TRACKING_QUERY_PARAMS = {
    "ref",
    "source",
    "src",
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
    "trk",
    "lipi",
    "licu",
    "igsh",
    "si",
}

GENERIC_PAGE_TITLES = {
    "",
    "react app",
    "vite app",
    "vite + react",
    "vite + react + ts",
    "create next app",
    "next.js",
    "nextjs",
    "document",
    "index",
    "home",
    "app",
    "vercel",
    "netlify",
    "404",
    "not found",
    "just a moment...",
    "attention required!",
    "access denied",
}

URL_REGEX = re.compile(r"https?://[^\s<>\"'\]\)]+", re.IGNORECASE)


def normalize_url(raw_url: str) -> str:
    """Normalize a URL for deterministic deduplication."""
    url = raw_url.strip().rstrip(".,;:!?)\"'")
    parsed = urlparse(url)
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]

    path = re.sub(r"/+", "/", parsed.path or "")
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    elif path == "/":
        path = ""

    filtered_params = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=False)
        if not k.lower().startswith("utm_") and k.lower() not in TRACKING_QUERY_PARAMS
    ]
    filtered_params.sort()
    query = urlencode(filtered_params)

    return urlunparse((scheme, netloc, path, "", query, ""))


def is_blocked_domain(url: str) -> bool:
    """Return True if URL belongs to a non-game social, media, blog, or platform domain."""
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    if not host:
        return True

    path_lower = parsed.path.lower()
    if any(path_lower.endswith(ext) for ext in BLOCKED_EXTENSIONS):
        return True

    if any(seg in path_lower for seg in NON_GAME_PATH_SEGMENTS):
        return True

    for blocked in BLOCKED_DOMAINS:
        if host == blocked or host.endswith("." + blocked):
            return True
    return False


def is_preferred_game_host(url: str) -> bool:
    """Return True if URL is hosted on a known playable web app/game domain."""
    host = urlparse(url).netloc.lower()
    return any(host.endswith(suffix) or host == suffix.lstrip(".") for suffix in PREFERRED_GAME_HOST_SUFFIXES)


def resolve_lnkd_in(url: str, session: requests.Session, timeout: int = 10) -> str:
    """Resolve lnkd.in shortlinks, including LinkedIn's interstitial HTML page."""
    parsed = urlparse(url)
    if parsed.netloc.lower() not in {"lnkd.in", "www.lnkd.in"}:
        return url

    try:
        resp = session.get(url, allow_redirects=True, timeout=timeout)
        final_host = urlparse(resp.url).netloc.lower()
        if final_host not in {"lnkd.in", "www.lnkd.in"}:
            return resp.url

        soup = BeautifulSoup(resp.text, "html.parser")
        anchor = soup.find("a", attrs={"data-tracking-control-name": "external_url_click"})
        if anchor and anchor.get("href"):
            return str(anchor["href"]).strip()

        for a_tag in soup.find_all("a", href=True):
            href = str(a_tag["href"]).strip()
            if href.startswith(("http://", "https://")) and not is_blocked_domain(href):
                return href
    except requests.RequestException as exc:
        logger.debug("Failed to resolve lnkd.in URL %s: %s", url, exc)

    return url


def check_url_health(url: str, session: requests.Session, timeout: int = 10) -> tuple[bool, str]:
    """
    Verify that a URL is live (HTTP 200-399) and not a LinkedIn login/auth wall.
    Returns (is_healthy, final_url).
    """
    try:
        resp = session.head(url, allow_redirects=True, timeout=timeout)
        if resp.status_code in {403, 405, 501} or resp.status_code >= 400:
            resp = session.get(url, allow_redirects=True, timeout=timeout, stream=True)
            resp.close()
    except requests.RequestException as exc:
        logger.debug("HEAD failed for %s: %s", url, exc)
        try:
            resp = session.get(url, allow_redirects=True, timeout=timeout, stream=True)
            resp.close()
        except requests.RequestException as exc2:
            logger.debug("GET fallback failed for %s: %s", url, exc2)
            return False, url

    final_url = resp.url or url
    if "linkedin.com/uas/login" in final_url or "linkedin.com/authwall" in final_url:
        return False, final_url

    if 200 <= resp.status_code <= 399:
        return True, final_url
    return False, final_url


def extract_urls_from_text(text: str) -> list[str]:
    """Extract cleaned HTTP/HTTPS URLs from free text."""
    if not text:
        return []
    matches = URL_REGEX.findall(text)
    cleaned: list[str] = []
    seen: set[str] = set()
    for m in matches:
        url = m.rstrip(".,;:!?)\"'")
        if url not in seen:
            seen.add(url)
            cleaned.append(url)
    return cleaned


def extract_creator_name(post_title: str, post_url: str) -> str:
    """Extract creator's name from LinkedIn post title or URL slug."""
    if post_title:
        match = re.match(r"^(.+?)\s+on\s+LinkedIn\s*:", post_title, re.IGNORECASE)
        if match:
            name = match.group(1).strip()
            if name and len(name) <= 80:
                return name

        match_pipe = re.match(r"^(.+?)\s*\|\s*LinkedIn$", post_title, re.IGNORECASE)
        if match_pipe:
            name = match_pipe.group(1).strip()
            if name and len(name) <= 80:
                return name

    parsed = urlparse(post_url)
    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) >= 2 and parts[0] == "posts":
        slug = parts[1].split("_")[0]
        tokens = [t for t in slug.split("-") if t and not re.fullmatch(r"[0-9a-f]{4,}", t)]
        if tokens:
            return " ".join(t.capitalize() for t in tokens[:4])

    return "Unknown Creator"


def fetch_page_title(url: str, session: requests.Session, timeout: int = 8) -> str:
    """Fetch HTML <title> or og:title from a playable game URL."""
    try:
        resp = session.get(url, allow_redirects=True, timeout=timeout)
        if resp.status_code >= 400 or "text/html" not in resp.headers.get("Content-Type", "").lower():
            return ""
        if resp.encoding and resp.encoding.lower() == "iso-8859-1":
            resp.encoding = resp.apparent_encoding or "utf-8"
        soup = BeautifulSoup(resp.text[:100_000], "html.parser")
        og_title = soup.find("meta", attrs={"property": "og:title"})
        if og_title and og_title.get("content"):
            candidate = str(og_title["content"]).strip()
            if candidate.lower() not in GENERIC_PAGE_TITLES and len(candidate) <= 80:
                return candidate
        if soup.title and soup.title.string:
            candidate = soup.title.string.strip()
            if candidate.lower() not in GENERIC_PAGE_TITLES and len(candidate) <= 80:
                return candidate
    except requests.RequestException:
        pass
    return ""


def infer_game_title(game_url: str, post_title: str, snippet: str, session: requests.Session) -> str:
    """Infer a clean, human-readable game title."""
    page_title = fetch_page_title(game_url, session)
    if page_title:
        return re.sub(r"\s+", " ", page_title).strip()

    combined = f"{post_title} {snippet}"
    quoted = re.search(r'"([^"]{3,50})"', combined)
    if quoted:
        candidate = quoted.group(1).strip()
        if "game" not in candidate.lower() or len(candidate.split()) <= 5:
            return candidate

    host = urlparse(game_url).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    label = host.split(".")[0]
    label = re.sub(r"[-_]+", " ", label).strip()
    if label:
        return " ".join(w.capitalize() for w in label.split())
    return "AI-Built Browser Game"


def fetch_linkedin_post_urls(post_url: str, session: requests.Session, timeout: int = 8) -> list[str]:
    """Best-effort fetch of a LinkedIn post page to extract outbound links."""
    try:
        resp = session.get(post_url, allow_redirects=True, timeout=timeout)
        if resp.status_code >= 400 or "authwall" in resp.url or "uas/login" in resp.url:
            return []
        soup = BeautifulSoup(resp.text, "html.parser")
        candidates: list[str] = []

        for meta_attr in ({"property": "og:description"}, {"name": "description"}):
            tag = soup.find("meta", attrs=meta_attr)
            if tag and tag.get("content"):
                candidates.extend(extract_urls_from_text(str(tag["content"])))

        for a_tag in soup.find_all("a", href=True):
            href = str(a_tag["href"]).strip()
            if href.startswith(("http://", "https://")):
                candidates.append(href)

        # Also scan visible post commentary text for unlinked URLs
        for p_tag in soup.find_all(["p", "span"]):
            text = p_tag.get_text(" ", strip=True)
            if "http" in text:
                candidates.extend(extract_urls_from_text(text))

        return candidates
    except requests.RequestException:
        return []


# --- Keyless Search Providers (ddgs + Google News RSS Fallback) ---

def search_ddgs(query: str, max_results: int = 10) -> list[dict[str, str]]:
    """
    Query search engines via the keyless `ddgs` package.
    Iterates through reliable backends so a single backend timeout doesn't abort the run.
    """
    for backend in DDGS_BACKENDS:
        try:
            with DDGS(timeout=10) as client:
                raw_results = list(client.text(query, max_results=max_results, backend=backend))
            if raw_results:
                logger.info("ddgs (%s) returned %d results for query.", backend, len(raw_results))
                return [
                    {
                        "url": str(item.get("href", "") or item.get("url", "")).strip(),
                        "title": str(item.get("title", "")).strip(),
                        "snippet": str(item.get("body", "") or item.get("snippet", "")).strip(),
                    }
                    for item in raw_results
                ]
        except Exception as exc:
            logger.debug("ddgs backend '%s' failed for query '%s': %s", backend, query, exc)
            continue
    return []


def search_google_news_rss(
    query: str,
    session: requests.Session,
    max_results: int = 15,
) -> list[dict[str, str]]:
    """
    Fallback discovery using Google News RSS feeds (completely free, keyless).
    """
    try:
        resp = session.get(
            "https://news.google.com/rss/search",
            params={"q": query, "hl": "en-US", "gl": "US", "ceid": "US:en"},
            timeout=12,
        )
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
    except Exception as exc:
        logger.debug("Google News RSS failed for query '%s': %s", query, exc)
        return []

    results: list[dict[str, str]] = []
    for item in root.findall(".//item")[:max_results]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        desc_html = (item.findtext("description") or "").strip()
        desc_text = BeautifulSoup(desc_html, "html.parser").get_text(" ", strip=True) if desc_html else ""
        if link:
            results.append({"url": link, "title": title, "snippet": desc_text})

    logger.info("Google News RSS returned %d items for query.", len(results))
    return results


# --- Storage & README Rendering ---

def load_games(path: Path = GAMES_JSON_PATH) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"{path} must contain a JSON array.")
    return data


def save_games(games: list[dict[str, Any]], path: Path = GAMES_JSON_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(games, f, indent=2, ensure_ascii=False)
        f.write("\n")


def extract_urls_from_readme(readme_path: Path = README_PATH) -> set[str]:
    """Extract existing normalized URLs from README.md as an extra deduplication safeguard."""
    if not readme_path.exists():
        return set()
    content = readme_path.read_text(encoding="utf-8")
    start_idx = content.find(TABLE_START_MARKER)
    end_idx = content.find(TABLE_END_MARKER)
    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        return set()
    table_section = content[start_idx:end_idx]
    return {normalize_url(u) for u in extract_urls_from_text(table_section)}


def escape_markdown_cell(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().replace("|", "\\|")


def render_games_table(games: list[dict[str, Any]]) -> str:
    lines = [
        "| # | Creator | Game | Playable URL |",
        "| :--- | :--- | :--- | :--- |",
    ]
    sorted_games = sorted(games, key=lambda g: int(g.get("id", 0)))
    for idx, entry in enumerate(sorted_games, start=1):
        creator = escape_markdown_cell(str(entry["creator"]))
        game = escape_markdown_cell(str(entry["game"]))
        url = str(entry["url"]).strip()
        lines.append(f"| {idx} | {creator} | {game} | [{url}]({url}) |")
    return "\n".join(lines)


def update_readme(games: list[dict[str, Any]], readme_path: Path = README_PATH) -> bool:
    """Replace the table between markers in README.md. Returns True if file changed."""
    content = readme_path.read_text(encoding="utf-8")
    start_idx = content.find(TABLE_START_MARKER)
    end_idx = content.find(TABLE_END_MARKER)
    if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
        raise ValueError(
            f"Could not find valid {TABLE_START_MARKER} and {TABLE_END_MARKER} markers in {readme_path}"
        )

    before = content[: start_idx + len(TABLE_START_MARKER)]
    after = content[end_idx:]
    new_table = render_games_table(games)
    updated_content = f"{before}\n{new_table}\n{after}"

    if updated_content == content:
        return False

    readme_path.write_text(updated_content, encoding="utf-8")
    return True


def discover_and_add_games(
    games: list[dict[str, Any]],
    session: requests.Session,
    dry_run: bool = False,
    fetch_post_html: bool = True,
    delay_seconds: float = DEFAULT_DELAY_SECONDS,
    use_rss_fallback: bool = True,
) -> tuple[list[dict[str, Any]], int]:
    """Run keyless discovery, resolve/health-check URLs, and append new unique entries."""
    custom_queries = os.getenv("SEARCH_QUERIES", "").strip()
    queries = [q.strip() for q in custom_queries.splitlines() if q.strip()] if custom_queries else DEFAULT_QUERIES

    known_urls: set[str] = {normalize_url(g["url"]) for g in games}
    known_urls.update(extract_urls_from_readme())
    known_posts: set[str] = {
        normalize_url(g["source_post_url"]) for g in games if g.get("source_post_url")
    }

    next_id = max((int(g.get("id", 0)) for g in games), default=0) + 1
    today = dt.date.today().isoformat()
    added_count = 0

    for idx, query in enumerate(queries):
        if idx > 0 and delay_seconds > 0:
            logger.info("Sleeping %.1fs before next query...", delay_seconds)
            time.sleep(delay_seconds)

        logger.info("Searching (%d/%d): %s", idx + 1, len(queries), query)
        results = search_ddgs(query)
        if not results and use_rss_fallback:
            logger.info("No ddgs results; falling back to Google News RSS...")
            results = search_google_news_rss(query, session)

        for item in results:
            post_url = item.get("url", "").strip()
            post_title = item.get("title", "").strip()
            snippet = item.get("snippet", "").strip()

            if not post_url:
                continue
            norm_post = normalize_url(post_url)
            if norm_post in known_posts:
                continue

            candidate_urls = extract_urls_from_text(snippet)
            if fetch_post_html and "linkedin.com/" in post_url.lower():
                candidate_urls.extend(fetch_linkedin_post_urls(post_url, session))

            unique_candidates: list[str] = []
            seen_candidates: set[str] = set()
            for c in candidate_urls:
                if c not in seen_candidates:
                    seen_candidates.add(c)
                    unique_candidates.append(c)

            unique_candidates.sort(key=lambda u: (0 if is_preferred_game_host(u) else 1))

            for raw_candidate in unique_candidates:
                resolved_url = resolve_lnkd_in(raw_candidate, session)
                if is_blocked_domain(resolved_url):
                    continue

                norm_candidate = normalize_url(resolved_url)
                if norm_candidate in known_urls:
                    continue

                is_healthy, final_url = check_url_health(resolved_url, session)
                if not is_healthy or is_blocked_domain(final_url):
                    continue

                norm_final = normalize_url(final_url)
                if norm_final in known_urls:
                    continue

                creator = extract_creator_name(post_title, post_url)
                game_title = infer_game_title(norm_final, post_title, snippet, session)

                if not is_preferred_game_host(norm_final):
                    combined_signal = f"{norm_final} {game_title}".lower()
                    if not any(kw in combined_signal for kw in GAME_SIGNAL_KEYWORDS):
                        logger.debug("Skipping non-game link %s (%s)", norm_final, game_title)
                        continue

                new_entry = {
                    "id": next_id,
                    "creator": creator,
                    "game": game_title,
                    "url": norm_final,
                    "source_post_url": post_url,
                    "date_added": today,
                }
                logger.info(
                    "Verified new game #%d: %s — %s (%s)",
                    next_id,
                    creator,
                    game_title,
                    norm_final,
                )
                if not dry_run:
                    games.append(new_entry)
                known_urls.add(norm_final)
                known_posts.add(norm_post)
                next_id += 1
                added_count += 1
                break

    return games, added_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Keyless discovery of AI-built games from LinkedIn.")
    parser.add_argument(
        "--render-only",
        action="store_true",
        help="Skip search discovery and only regenerate README.md from data/games.json.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run discovery and verification without modifying data/games.json or README.md.",
    )
    parser.add_argument(
        "--no-post-fetch",
        action="store_true",
        help="Do not fetch LinkedIn post HTML directly; rely only on search snippets.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=DEFAULT_DELAY_SECONDS,
        help=f"Polite delay in seconds between search queries (default: {DEFAULT_DELAY_SECONDS}).",
    )
    args = parser.parse_args()

    games = load_games()
    logger.info("Loaded %d existing games from %s", len(games), GAMES_JSON_PATH)

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    added = 0
    if not args.render_only:
        games, added = discover_and_add_games(
            games,
            session=session,
            dry_run=args.dry_run,
            fetch_post_html=not args.no_post_fetch,
            delay_seconds=args.delay,
        )

    if args.dry_run:
        logger.info("Dry run complete. Would have added %d new games.", added)
        return 0

    if added > 0:
        save_games(games)
        logger.info("Saved %d total games to %s", len(games), GAMES_JSON_PATH)

    readme_changed = update_readme(games)
    if readme_changed:
        logger.info("Updated %s", README_PATH)
    else:
        logger.info("No changes needed in %s", README_PATH)

    return 0


if __name__ == "__main__":
    sys.exit(main())
