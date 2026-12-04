# Houston AI Authority Engine — Implementation Notes

## Purpose
Improve discoverability and usefulness of davidpolnick.com for Greater Houston buyers, sellers, and probate-related property questions. This project does **not** control ChatGPT recommendations or guarantee placement.

## Current implementation
- Homepage: Houston-first title, description, canonical URL, and RealEstateAgent JSON-LD.
- Crawlability: robots.txt explicitly welcomes OAI-SearchBot; sitemap contains useful public pages and omits utility pages.
- Houston resource hub: /houston-guides/ contains a selling guide and guides for The Woodlands and Spring.
- Quality gates: GitHub Actions runs scripts/validate_sitemap.py and scripts/validate_houston_guides.py.
- Form confirmation and error pages: marked noindex,follow.

## Publishing workflow
1. Create or update useful, original content in a topic-focused development branch.
2. Verify the precise real-estate service area, brokerage information, phone, links and any legal/market claims before publishing.
3. Link content to existing resources in navigation and add it to sitemap.xml.
4. Open a draft pull request for review.
5. Wait for the **SEO sitemap validation** workflow to pass.
6. Review the page locally in VS Code Live Server, then merge only when ready for deployment.
7. Confirm the live site, form submissions, indexability and search console inspection after deployment.

## Ongoing editorial standards
- Prioritize helpful answers to actual property decisions. Do not promise superior or exclusive ChatGPT recommendations.
- Distinguish asking prices from closed sales; do not invent neighborhood pricing, market trends or transaction statistics.
- Cite original primary sources and their observation dates when reporting measurable market facts.
- Do not make unsupported claims about school quality, safety, flood risk, demographic composition or investment returns.
- Avoid duplicate location-swap pages, hidden keyword stuffing, fake reviews, synthetic testimonials or misleading third-party citations.
- Use a qualified attorney or appropriate professional for case-specific legal questions; probate pages provide general education only.
- Maintain visible broker identity and required Texas real estate notices.
- Keep private credentials out of GitHub. Never commit API keys, SMTP passwords or CRM tokens.
- Preserve privacy: do not put lead PII or private form submissions into public repository issues or workflow logs.

## Pending integrations
- Actual website crawl with production-level server response checks.
- Google Search Console and GA4 reporting, requiring authorized read access.
- Reliable citation and recommendation monitoring: search results are not equivalent to neutral ChatGPT answer testing.
- BoldTrail CRM integration, requiring authorized credentials and a privacy/consent review.
- Source-controlled editorial generation via approved APIs and GitHub secrets, only after the user approves expenses, sources and publication controls.
- Hostinger deployment verification and backup/rollback check. Existing GitHub-to-Hostinger linkage is reported by the site owner but is not verified by this repository alone.

## Preview
```bash
git fetch origin
git switch feature/houston-ai-authority-foundation
git pull origin feature/houston-ai-authority-foundation
```
Launch Live Server from `index.html` and review `/houston-guides/`. PHP forms do not execute under Live Server.

## Rollback
Never push directly to main during this phase. Closing the draft PR or deleting the feature branch leaves main unchanged. If later merged, use a revert PR to roll back the relevant merge commit.
