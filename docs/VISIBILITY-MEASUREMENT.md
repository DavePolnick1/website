# Phase 3 — Search visibility and website health

This phase adds **measurement infrastructure**, not a guaranteed way to alter recommendations by ChatGPT or other AI platforms.

## Existing Google Analytics 4

The website already uses GA4 measurement ID `G-7R8TY6GBZ8` on the original pages. The shared `assets/js/site.js` script now loads that same property on pages without the original inline Google tag, including Houston guides. It avoids duplicate script injection on pages that already load Google Analytics.

It also emits a `contact_intent` event for clicks on phone, email and contact-page links. **These events indicate engagement, not successful form submissions, qualified leads, or booked appointments.** Do not use them as a conversion proxy without separate follow-up verification.

### Suggested GA4 exploration
- Filter landing-page path beginning `/houston-guides/`.
- Compare acquisition channel and source/medium.
- For ChatGPT-related referrals inspect `chatgpt.com`, `chat.openai.com`, or other identified sources as appropriate. Referral source availability varies by browser and app. Direct traffic cannot safely be attributed to AI.
- Compare `contact_intent` by page and method. Confirm actual submissions through the form and CRM before reporting leads.
- Do not publish personal contact information, analytics credentials or user-level events to the repository.

## Weekly public website monitor

GitHub Actions workflow: `.github/workflows/public-site-health.yml`

- Scheduled Tuesdays at 15:00 UTC (9 a.m. CST / 10 a.m. CDT)
- Can also be run manually from **Actions → Weekly public site health report → Run workflow**
- Checks selected public URLs for HTTP responses, canonical tags, descriptions, titles, robots and sitemap signals
- Produces `public-site-monitor.md` and `public-site-monitor.json` as downloadable artifacts, retained 30 days
- Reports can be inaccurate when anti-bot services deny access. Read an HTTP 403 or 429 as a check failure requiring investigation, not proof the page is offline.
- Public HTTP checks **cannot** confirm Search Console indexing, AI citations, ranking positions, or whether ChatGPT recommends an agent.

To run locally:

```bash
python3 scripts/monitor_public_site.py --output reports/manual
```

The command returns zero by default even when public checks find issues so the GitHub workflow can upload the complete report. Add `--strict` to fail on issues in a local audit.

## Search Console query analysis

The project includes a local report generator for Search Console CSV query exports. It works offline, does not use credentials, and keeps output under the ignored `reports/` folder.

1. Open Google Search Console → Performance → Search results, select a comparison period and export query data to CSV.
2. Save the CSV locally, **not in the Git repository**.
3. Run:

```bash
python3 scripts/analyze_gsc_export.py /path/to/Queries.csv --output reports/gsc-baseline.md
```

The report groups branded vs non-branded queries, seller, buyer, probate, recommendation and place-name themes. Query categories can overlap; do not sum them. Exports may exclude anonymized queries.

Search Console must be verified and accessible to the property owner. There is **no Search Console account connection or verified organic performance baseline** in this code.

## AI recommendation measurement

For an actual independent AI recommendation share, define an impartial repeatable sample of consumer queries, city/service constraints, test dates, response model and personalization controls; retain raw results and count explicit agent mentions. Do not treat generic search results, a branded custom GPT, or a chat with the agent's owner as unbiased recommendation-rate measurements.

## Review before deployment

- Confirm GA4 property ID is correct and analytics use matches the site's privacy and consent practices.
- Verify `node --check assets/js/site.js` and unit tests pass in GitHub Actions.
- Preview the Houston guides in Live Server and inspect browser console.
- Merge only after review; release runs through the existing GitHub-to-Hostinger pipeline.

## Future integration

A Google Search Console connection, GA4 read access, CRM conversion tracking and independent AI recommendation testing can make these reports meaningful. They are not claimed as complete here.
