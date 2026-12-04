#!/usr/bin/env python3
"""Validate the static XML sitemap against tracked HTML and suppress utility pages."""
from pathlib import Path
import xml.etree.ElementTree as ET
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://davidpolnick.com"
SITEMAP = ROOT / "sitemap.xml"

def main():
    tree = ET.parse(SITEMAP)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [node.text.strip() for node in tree.findall(".//sm:loc", ns) if node.text]
    problems = []
    for url in urls:
        parts = urlparse(url)
        if parts.scheme != "https" or parts.netloc != "davidpolnick.com":
            problems.append(f"Unexpected sitemap host: {url}")
            continue
        relative = unquote(parts.path).lstrip("/")
        target = ROOT / relative
        if not target.suffix:
            target /= "index.html"
        if not target.is_file():
            problems.append(f"Missing page: {url} -> {target.relative_to(ROOT)}")
        if "thank-you" in relative or relative in {"privacy-policy.html", "terms-of-service.html"}:
            problems.append(f"Utility page should not be in sitemap: {url}")
    if len(urls) != len(set(urls)):
        problems.append("Duplicate URLs in sitemap")
    if problems:
        raise SystemExit("\n".join(problems))
    print(f"Validated {len(urls)} sitemap URLs")

if __name__ == "__main__":
    main()
