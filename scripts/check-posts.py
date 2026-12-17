#!/usr/bin/env python3
"""Check blog posts for front matter limits, banned words, banned items and broken links.

Usage: python3 scripts/check-posts.py [--links] [--log /tmp/aeo-api-blog-check.log] [file ...]
With no files it checks every post in src/content/posts. Exit code 1 when any post fails.
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
import urllib.request
from pathlib import Path

POSTS = Path(__file__).resolve().parent.parent / "src" / "content" / "posts"

BANNED_WORDS = [
    r"surfaces?", r"envelope", r"any language", r"seamless(ly)?", r"powerful", r"robust", r"effortless(ly)?",
    r"streamlined?", r"comprehensive", r"intuitive", r"sophisticated", r"cutting-edge", r"flexible", r"flexibility",
    r"unlock(s|ed|ing)?", r"leverag(e|es|ed|ing)", r"harness(es|ed|ing)?", r"empower(s|ed|ing)?", r"enhanc(e|es|ed|ing)",
    r"optimi[sz](e|es|ed|ing|ation|ations)", r"designed to simplify", r"makes it easy to", r"best suited for",
    r"depending on your needs", r"mint(s|ed|ing)?", r"echo(es|ed|ing)?", r"verbatim", r"idempoten\w+", r"deduplicat\w+",
    r"fan(s|ned)? out", r"grab(s|bed|bing)?", r"pull(s|ed)? down", r"spin(s)? up", r"stand(s)? up", r"wire(s|d)? up",
    r"hook(s|ed)? up", r"drop(s|ped)? in",
    r"delve", r"tapestry", r"realm", r"ever-evolving", r"dive into", r"deep dive", r"in today's", r"look no further",
    r"at the end of the day", r"moreover", r"furthermore", r"in conclusion", r"crucial", r"pivotal", r"testament",
    r"game-changer", r"landscape", r"navigate", r"unparalleled", r"holistic", r"elevate", r"supercharge", r"revolutioni[sz]e",
    r"it's worth noting", r"it is worth noting", r"whether you're",
]
BANNED_PATTERNS = {
    "em dash": r"—",
    "arrow or symbol": r"[←-⇿✓✔✅❌★☆·•●○■□]",
    "emoji": r"[\U0001f300-\U0001faff☀-⛿]",
    "reading-time estimate": r"\b\d+\s*(minute|min)s?\s+read\b|\babout (five|ten|two|three|\d+) minutes\b",
    "html tag, pill, chip or badge": r"<(span|kbd|mark|button|div|img|a|badge|chip)\b",
    "badge image": r"img\.shields\.io|!\[[^\]]*\]\([^)]*badge",
    "bold label list item": r"^\s*[-*] \*\*[^*\n]+:?\*\*\s*[:–-]",
    "legal, trademark or affiliation copy": r"trademark|not affiliated|affiliated with|endorsement|disclaimer|all rights reserved",
    "provider name": r"scrapingdog|scraping dog|bright ?data|serpapi|apify|oxylabs|smartproxy|zenrows|scraperapi|scrapingbee|dataforseo|reviewshake|outscraper|serper\b|webshare|crawlbase|proxycurl|rapidapi|zyte|scrapfly",
    "customer-facing banned word": r"\bsynup\b|\bheadless\b",
    "keyword volume or research mention": r"search volume|monthly searches|keyword research|\bdataforseo\b",
}

REQUIRED = ("title", "seoTitle", "description", "pubDate")


def front_matter(text: str) -> tuple[dict[str, str], str]:
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}, text
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip().strip('"')
    return data, text[match.end():]


def strip_code(body: str) -> str:
    return re.sub(r"```.*?```", " ", body, flags=re.S)


def check_links(body: str, log: logging.Logger) -> list[str]:
    problems = []
    for url in sorted(set(re.findall(r"\]\((https?://[^)\s]+)\)", body))):
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                status = response.status
        except Exception as exc:
            status = getattr(exc, "code", None) or str(exc)
        log.info("link %s -> %s", url, status)
        if status != 200:
            problems.append(f"link {url} returned {status}")
    return problems


def check(path: Path, log: logging.Logger, links: bool) -> list[str]:
    text = path.read_text(encoding="utf-8")
    data, body = front_matter(text)
    problems: list[str] = []
    for key in REQUIRED:
        if not data.get(key):
            problems.append(f"front matter {key} is missing")
    if "tags" in data or "canonical" in data:
        problems.append("front matter has tags or canonical, which this blog does not use")
    if len(data.get("seoTitle", "")) > 60:
        problems.append(f"seoTitle is {len(data['seoTitle'])} characters (60 at most)")
    if not 140 <= len(data.get("description", "")) <= 160:
        problems.append(f"description is {len(data.get('description', ''))} characters (140 to 160)")
    h1s = re.findall(r"^# ", body, re.M)
    if h1s:
        problems.append("body has an H1; the title front matter is the H1")
    words = len(body.split())
    if not 1000 <= words <= 2000:
        problems.append(f"body is {words} words (1000 to 2000)")
    if len(re.findall(r"^## ", body, re.M)) < 4:
        problems.append("fewer than 4 H2 sections")
    prose = strip_code(text)
    lowered = prose.lower()
    for word in BANNED_WORDS:
        for hit in re.finditer(rf"(?<![\w-]){word}(?![\w-])", lowered):
            problems.append(f"banned word {hit.group(0)!r}")
    for label, pattern in BANNED_PATTERNS.items():
        for hit in re.finditer(pattern, prose if label != "em dash" else text, re.I | re.M):
            problems.append(f"banned item ({label}): {hit.group(0).strip()!r}")
    for url in re.findall(r"\]\((/[^)]*)\)", body):
        problems.append(f"relative link {url}: use a full https URL")
    if links:
        problems.extend(check_links(body, log))
    return problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="*")
    parser.add_argument("--links", action="store_true", help="fetch every external link and report non-200")
    parser.add_argument("--log", default="/tmp/aeo-api-blog-check.log")
    opts = parser.parse_args()

    log = logging.getLogger("check-posts")
    log.setLevel(logging.INFO)
    fmt = logging.Formatter("[%(asctime)s] check-posts %(levelname)s %(message)s")
    for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(opts.log)):
        handler.setFormatter(fmt)
        log.addHandler(handler)

    files = [Path(f) for f in opts.files] or sorted(POSTS.glob("*.md"))
    log.info("checking %d post(s)", len(files))
    failed = 0
    for path in files:
        problems = check(path, log, opts.links)
        if problems:
            failed += 1
            for problem in sorted(set(problems)):
                log.error("FAIL %s: %s", path.name, problem)
        else:
            log.info("PASS %s", path.name)
    log.info("result: %d of %d failed", failed, len(files))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
