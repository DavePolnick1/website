#!/usr/bin/env python3
"""Offline quality checks for newly published Houston guide pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = [ROOT / "houston-guides" / file for file in (
    "index.html", "houston-home-selling-guide.html",
    "the-woodlands-realtor-guide.html", "spring-texas-realtor-guide.html"
)]

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings = []
        self.links = []
        self.canonicals = []
        self.descriptions = []
        self.jsonld = []
        self._script = False
        self._script_text = ""
        self._in_h1 = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self._in_h1 = True
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "link" and "canonical" in a.get("rel", "").split():
            self.canonicals.append(a.get("href", ""))
        if tag == "meta" and a.get("name", "").lower() == "description":
            self.descriptions.append(a.get("content", ""))
        if tag == "script" and a.get("type") == "application/ld+json":
            self._script = True
            self._script_text = ""

    def handle_data(self, data):
        if self._in_h1:
            self.headings.append(data)
        if self._script:
            self._script_text += data

    def handle_endtag(self, tag):
        if tag == "h1":
            self._in_h1 = False
        if tag == "script" and self._script:
            self._script = False
            self.jsonld.append(self._script_text)

def check_page(path):
    errors = []
    parser = PageParser()
    parser.feed(path.read_text(encoding="utf-8"))
    expected = "https://davidpolnick.com/" + path.relative_to(ROOT).as_posix()
    if path.name == "index.html":
        expected = "https://davidpolnick.com/houston-guides/"
    if parser.canonicals != [expected]:
        errors.append("Missing or incorrect canonical URL")
    if len(parser.descriptions) != 1 or not 70 <= len(parser.descriptions[0]) <= 200:
        errors.append("Expected one useful meta description")
    if not "".join(parser.headings).strip():
        errors.append("Missing h1")
    for body in parser.jsonld:
        try:
            json.loads(body)
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON-LD: {exc}")
    if "Information About Brokerage Services" not in path.read_text(encoding="utf-8"):
        errors.append("Missing brokerage services link")
    if "Consumer Protection Notice" not in path.read_text(encoding="utf-8"):
        errors.append("Missing consumer notice link")
    for href in parser.links:
        u = urlparse(href)
        if u.scheme in ("mailto", "tel") or u.netloc:
            continue
        if u.scheme or href.startswith("#"):
            continue
        target = (path.parent / unquote(u.path)).resolve()
        if not u.path:
            continue
        if target.is_dir():
            target /= "index.html"
        if not target.is_relative_to(ROOT) or not target.is_file():
            errors.append(f"Broken internal link: {href}")
    return errors

def main():
    failures = []
    for path in PAGES:
        if not path.is_file():
            failures.append(f"Missing page: {path}")
            continue
        for error in check_page(path):
            failures.append(f"{path.relative_to(ROOT)}: {error}")
    if failures:
        print("\n".join(failures), file=sys.stderr)
        raise SystemExit(1)
    print(f"Validated {len(PAGES)} Houston guide pages: metadata, JSON-LD, links and disclosures.")

if __name__ == "__main__":
    main()
