#!/usr/bin/env python3
"""Create review-only website changes from structured, editorially approved draft files.

This script never accesses an LLM, publishes to a live site, or edits data sources.
GitHub Actions creates a pull request; humans decide whether to merge it.
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "content" / "review-queue"
GUIDES = ROOT / "houston-guides"
SITEMAP = ROOT / "sitemap.xml"
HUB = GUIDES / "index.html"
BEGIN = "<!-- STAGED-GUIDES:START -->"
END = "<!-- STAGED-GUIDES:END -->"
DOMAIN = "https://davidpolnick.com"

def escape(value):
    return html.escape(value, quote=True)

def replace_block(original, text, label):
    if original.count(BEGIN) != 1 or original.count(END) != 1:
        raise ValueError(f"{label}: missing or repeated staged guide markers")
    start = original.index(BEGIN) + len(BEGIN)
    finish = original.index(END)
    if finish < start:
        raise ValueError(f"{label}: reversed markers")
    return original[:start] + "\n" + text + "\n" + original[finish:]

def load_entries():
    entries = []
    slugs = set()
    for path in sorted(QUEUE.glob("*.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        if item.get("status") != "ready_for_review":
            continue
        slug = item.get("slug", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"{path}: invalid slug")
        if slug in slugs:
            raise ValueError(f"{path}: duplicate slug")
        slugs.add(slug)
        for key in ("title", "description", "heading", "intro", "community"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"{path}: missing {key}")
        if not 70 <= len(item["description"]) <= 200:
            raise ValueError(f"{path}: meta description must be 70-200 characters")
        if len(item.get("sections", [])) < 4 or len(item.get("faq", [])) < 2:
            raise ValueError(f"{path}: at least four sections and two FAQs required")
        for section in item["sections"]:
            if not section.get("heading") or len(section.get("body", "")) < 120:
                raise ValueError(f"{path}: section heading and substantive body required")
        for faq in item["faq"]:
            if not faq.get("question") or not faq.get("answer"):
                raise ValueError(f"{path}: question and answer required")
        entries.append(item)
    return entries

def render_page(item):
    slug = item["slug"]
    url = f"{DOMAIN}/houston-guides/{slug}.html"
    title = escape(item["title"])
    description = escape(item["description"])
    heading = escape(item["heading"])
    intro = escape(item["intro"])
    community = escape(item["community"])
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": url, "url": url,
             "name": item["title"], "description": item["description"],
             "author": {"@id": "https://davidpolnick.com/#agent"}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": f["question"],
                 "acceptedAnswer": {"@type": "Answer", "text": f["answer"]}}
                for f in item["faq"]]}
        ]
    }
    structured = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")
    sections = "\n".join(
        f'<section class="section"><div class="container" style="max-width:850px">'
        f'<h2>{escape(s["heading"])}</h2><p>{escape(s["body"])}</p></div></section>'
        for s in item["sections"]
    )
    faqs = "\n".join(
        f'<details><summary>{escape(f["question"])}</summary><p>{escape(f["answer"])}</p></details>'
        for f in item["faq"]
    )
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | David Polnick, Realtor</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:title" content="{title}">
<meta property="og:description" content="{description}"><meta property="og:url" content="{url}">
<link rel="icon" type="image/svg+xml" href="../assets/img/favicon-house.svg">
<link rel="stylesheet" href="../assets/css/styles.css">
<script type="application/ld+json">{structured}</script></head>
<body>
<div class="topbar"><div class="container inner"><div>Serving Greater Houston</div>
<div><a href="tel:+18323810915">Call or Text (832) 381-0915</a></div></div></div>
<header class="site-header"><div class="container inner">
<a class="brand" href="../index.html"><span class="brand-mark"><img src="../assets/img/exp-white-logo.png" alt="eXp Realty logo"></span><span class="brand-copy"><strong>David Polnick, Realtor</strong><span>Residential · Commercial · Probate</span></span></a>
<nav class="nav"><a href="../index.html">Home</a><a href="../residential.html">Residential</a><a href="../probate/">Probate</a><a href="index.html">Houston Guides</a><a href="../contact.html" class="btn">Contact</a></nav></div></header>
<main>
<section class="section alt"><div class="container" style="max-width:850px">
<div class="kicker">{community} Real Estate</div><h1>{heading}</h1>
<p class="lead" style="color:#41382f">{intro}</p>
<a class="btn" href="../contact.html">Discuss your real estate goals</a></div></section>
{sections}
<section class="section alt"><div class="container" style="max-width:850px">
<h2>Frequently asked questions</h2>{faqs}</div></section>
<section class="section"><div class="container" style="max-width:850px">
<h2>Plan with local expertise</h2><p>These materials are general educational guidance, not a valuation, legal opinion, or prediction. Confirm current property and transaction details with qualified professionals.</p>
<p><a href="index.html">More Houston real estate guides</a> · <a href="../sell/">Seller resources</a> · <a href="../probate/">Probate resources</a></p>
<a class="btn" href="../contact.html">Request a consultation</a></div></section>
</main>
<footer class="footer"><div class="container footer-grid">
<div><h3>David Polnick, Realtor</h3><p>Serving Greater Houston</p></div>
<div><h3>Contact</h3><p><a href="tel:+18323810915">(832) 381-0915</a><br><a href="mailto:davidpolnickrealestate@gmail.com">davidpolnickrealestate@gmail.com</a></p><p class="small">Brokered by eXp Realty, LLC<br>One Riverway, Ste. 1700, Houston, TX 77056</p></div>
<div><h3>Consumer information</h3><p><a href="https://www.har.com/mhf/terms/dispBrokerInfo?sitetype=aws&amp;cid=808866">Information About Brokerage Services</a></p>
<p><a href="https://content.harstatic.com/pdf/TREC_CPN.pdf">Texas Real Estate Commission Consumer Protection Notice</a></p>
<p><a href="../privacy-policy.html">Privacy Policy</a></p></div></div></footer>
<script src="../assets/js/site.js"></script></body></html>
"""

def main():
    entries = load_entries()
    for item in entries:
        dest = GUIDES / f'{item["slug"]}.html'
        dest.write_text(render_page(item), encoding="utf-8")
    hub = HUB.read_text(encoding="utf-8")
    cards = "\n".join(
        f'<section class="section"><div class="container"><article class="card">'
        f'<h2>{escape(item["heading"])}</h2><p>{escape(item["description"])}</p>'
        f'<a class="btn" href="{quote(item["slug"])}.html">Read guide</a>'
        f'</article></div></section>'
        for item in entries
    )
    HUB.write_text(replace_block(hub, cards, str(HUB)), encoding="utf-8")
    sitemap = SITEMAP.read_text(encoding="utf-8")
    locs = "\n".join(
        f'  <url><loc>{DOMAIN}/houston-guides/{quote(item["slug"])}.html</loc></url>'
        for item in entries
    )
    new_sitemap = replace_block(sitemap, locs, str(SITEMAP))
    ET.fromstring(new_sitemap)
    SITEMAP.write_text(new_sitemap, encoding="utf-8")
    print(f"Prepared {len(entries)} reviewed-queue guide(s). No direct publication performed.")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"Content staging failed: {exc}", file=sys.stderr)
        sys.exit(1)
