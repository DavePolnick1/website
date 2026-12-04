#!/usr/bin/env python3
"""Public HTTP monitor: availability and discoverability, not search ranking.

Fetches only known public URLs. Outputs JSON + Markdown reports for GitHub Actions
artifacts; never writes to the production website or claims search indexing.
"""
import argparse
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import ssl
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://davidpolnick.com"
AGENT = "KeyChangeSiteMonitor/1.0 (+https://davidpolnick.com/)"
TIMEOUT = 18
CHECK_PATHS = [
    "/", "/residential.html", "/probate/", "/sell/", "/houston-guides/",
    "/houston-guides/houston-home-selling-guide.html",
    "/houston-guides/the-woodlands-realtor-guide.html",
    "/houston-guides/spring-texas-realtor-guide.html",
    "/houston-guides/conroe-texas-real-estate-guide.html",
    "/houston-guides/katy-texas-real-estate-guide.html",
    "/houston-guides/cypress-texas-real-estate-guide.html",
    "/sitemap.xml", "/robots.txt"
]

class PageSignals(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonicals = []
        self.descriptions = []
        self.title = ""
        self._in_title = False
        self.robots = []
        self.structured_data = 0

    def handle_starttag(self, tag, attributes):
        d = dict(attributes)
        if tag == "title":
            self._in_title = True
        if tag == "link" and "canonical" in d.get("rel", "").lower().split():
            self.canonicals.append(d.get("href"))
        if tag == "meta" and d.get("name", "").lower() == "description":
            self.descriptions.append(d.get("content", ""))
        if tag == "meta" and d.get("name", "").lower() == "robots":
            self.robots.append(d.get("content", ""))
        if tag == "script" and d.get("type") == "application/ld+json":
            self.structured_data += 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data.strip()

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

def inspect(path, raw, content_type):
    problems = []
    details = {}
    if path == "/robots.txt":
        content = raw.decode("utf-8", errors="replace").lower()
        details["sitemap_declared"] = "sitemap:" in content
        details["oai_searchbot_declared"] = "user-agent: oai-searchbot" in content
        if not details["sitemap_declared"]:
            problems.append("robots.txt missing sitemap declaration")
    elif path == "/sitemap.xml":
        try:
            root = ET.fromstring(raw)
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locs = [x.text for x in root.findall(".//s:loc", ns)]
            details["url_count"] = len(locs)
            details["has_houston_hub"] = ORIGIN + "/houston-guides/" in locs
            if not details["has_houston_hub"]:
                problems.append("Sitemap missing Houston guide hub")
        except ET.ParseError:
            problems.append("Invalid sitemap XML")
    elif path.endswith("/") or path.endswith(".html"):
        parsed = PageSignals()
        parsed.feed(raw.decode("utf-8", errors="replace"))
        expected = ORIGIN + path
        details = {
            "title": parsed.title,
            "canonical": parsed.canonicals[0] if len(parsed.canonicals) == 1 else None,
            "description_present": bool(parsed.descriptions),
            "structured_data_blocks": parsed.structured_data
        }
        if not parsed.title:
            problems.append("Missing HTML title")
        if parsed.canonicals != [expected]:
            problems.append("Missing/unexpected canonical")
        if not parsed.descriptions:
            problems.append("Missing meta description")
        if any("noindex" in x.lower() for x in parsed.robots):
            problems.append("Unexpected noindex")
    return details, problems

def fetch_public(path):
    requested = ORIGIN + path
    request = Request(requested, headers={"User-Agent": AGENT, "Accept": "text/html,application/xml,text/plain"})
    try:
        with urlopen(request, timeout=TIMEOUT, context=ssl.create_default_context()) as r:
            code = r.status
            final_url = r.geturl()
            content_type = r.headers.get("Content-Type", "")
            body = r.read(3_000_000)
            if not final_url.startswith(ORIGIN + "/") and final_url != ORIGIN:
                return {"path": path, "status": code, "issues": ["Unexpected redirect to another origin"]}
            issues = []
            if code != 200:
                issues.append(f"Unexpected HTTP {code}")
            if path.endswith(".html") or path.endswith("/"):
                if "html" not in content_type.lower():
                    issues.append("Unexpected non-HTML content type")
            signals, findings = inspect(path, body, content_type)
            issues.extend(findings)
            return {"path": path, "status": code, "final_url": final_url,
                    "signals": signals, "issues": issues}
    except (HTTPError, URLError, TimeoutError, OSError) as error:
        return {"path": path, "status": None, "issues": [str(error)]}

def report(records):
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return {"created_at_utc": stamp, "origin": ORIGIN,
            "note": "Public HTTP signals only. Not a search indexing or ChatGPT recommendation measurement.",
            "ok": all(not x["issues"] for x in records), "checks": records}

def write_report(payload, directory):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "public-site-monitor.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Greater Houston public website monitor", "",
        f'Checked: {payload["created_at_utc"]}', "",
        "These are HTTP and on-page checks, **not** Google indexing, search position, or ChatGPT recommendation metrics.", "",
        "| URL path | HTTP | Result |", "|---|---:|---|"
    ]
    for x in payload["checks"]:
        result = "; ".join(x["issues"]) if x["issues"] else "PASS"
        lines.append(f'| \`{x["path"]}\` | {x.get("status") or "error"} | {result.replace("|", "/")} |')
    lines += ["", "## Follow-up", "Investigate failing URLs, then verify Google Search Console and Google Analytics independently."]
    (directory / "public-site-monitor.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "reports" / "latest")
    parser.add_argument("--strict", action="store_true", help="Return nonzero on failed public checks")
    args = parser.parse_args()
    output = report([fetch_public(path) for path in CHECK_PATHS])
    write_report(output, args.output)
    print(f'{len(output["checks"])} public pages checked; {sum(bool(x["issues"]) for x in output["checks"])} with findings')
    if args.strict and not output["ok"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
