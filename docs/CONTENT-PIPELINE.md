# Houston Authority Engine — Editorial Staging

The website uses a **review-first** publishing model. The weekly GitHub Action does not call an AI model, buy services, merge changes, or publish to Hostinger.

## Draft content format
Add a UTF-8 JSON file under `content/review-queue/`. Required fields:

- `status`: `ready_for_review` or another status to skip staging
- `slug`: lowercase letters/numbers with hyphens
- `community`, `title`, `heading`, `description` (70–200 characters), `intro`
- `sections`: at least four `{"heading": "...", "body": "..."}` items; bodies at least 120 characters
- `faq`: at least two `{"question": "...", "answer": "..."}` items

The initial sample is `sugar-land.json`. The staging script renders HTML using the existing site CSS, adds a homepage-hub link, and populates the sitemap between designated managed markers.

## Validation

```bash
python3 scripts/stage_houston_content.py
python3 scripts/validate_sitemap.py
python3 scripts/validate_houston_guides.py
```

**Note:** Running the staging script locally edits the working tree and creates generated pages. The script is deterministic and can be rerun; check `git diff` before committing. It does not call any API or make external changes.

## Weekly GitHub workflow
`.github/workflows/stage-houston-guides.yml` runs every Monday at 14:00 UTC (8 a.m. CST / 9 a.m. CDT), or manually from GitHub Actions. It attempts to open/update a draft PR on `automation/houston-guides-review`, subject to repository Actions permission settings.

Nothing reaches the live site unless the resulting PR is reviewed and merged into `main`. The existing GitHub-to-Hostinger deployment then handles publishing.

### Editorial approval checklist
1. Confirm every factual claim, community statement, current broker affiliation and contact information.
2. Verify facts from primary sources and date any changing data.
3. Avoid false endorsements, exaggerated ranking claims, location-swap duplicates and fabricated testimonials.
4. Review applicable TREC advertising disclosures and fair housing requirements.
5. Check the text and layout on phone and desktop, and test the local links.
6. Confirm GitHub CI and the generated sitemap pass before merging.

The content queue is not an automatic writing agent. For autonomous generation later, use a separate draft-production component with approved data sources, budget limits, content screening and a human approval gate.

## Troubleshooting
If the workflow cannot create a pull request, check repository **Settings → Actions → General → Workflow permissions** for the "Allow GitHub Actions to create and approve pull requests" option. Do not enable broader write permissions than the workflow needs.

If a draft PR is open but new queue additions are missing, check that their status is `ready_for_review` and their JSON passes validation. Do not commit secrets or personal customer data in the queue.

## Future reporting
GA4 and Search Console should be accessed through authorized integrations, not guessed from public search results. Neutral AI recommendation tests must be measured independently from this chat.
