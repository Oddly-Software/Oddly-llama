# Research site maintenance

The research site lives in `research-handover/oddly-llama-site-v3/` (the folder name is historical). It is the master copy and is current through the Inkling v0.4.5 acceptance on 3 December 2026. `references/oddly-llama-site-v4.zip` is the older archived copy it grew from; do not extract it over the live site. The site is local only: it is not deployed anywhere, and nothing publishes it automatically. Public deployment needs the owner's approval.

The site still uses provisional styling. Moving it onto the official Oddly Software brand (tokens, fonts and logo from the brand repository) is an open item.

For every material code, test or roadmap update, in the same session:

1. Read `data.json`, `site.js`, `build.py`, the site README and `HANDOVER.md`. Keep the historical dated report and every older devlog entry unchanged. Add new results with provenance from `Testing/`; keep overlapping snapshots and repeated attempts distinct.
2. Add a devlog entry with an entry-local interactive control and a dated roadmap snapshot (`SKILL.md`). Report failed runs, incomplete telemetry and regressions. Do not invent targets, promote defaults or confuse dispatch coverage with performance.
3. Update the home page, benchmark explorer, showcase, live report and devlog through the shared `data.json`, using the existing schema. Run `python3 build.py`; never edit the generated `data.js` by hand.
4. Run `python3 research-handover/scripts/check_site.py research-handover/oddly-llama-site-v3 --rebuild`. Render the pages in Brave headless at desktop and narrow widths and check controls, links and reduced motion where possible. Report skipped checks. Update the site `HANDOVER.md`.
5. Use `MASTER-ROADMAP.md` as the canonical sequence. Do not mark a model supported without validation. Keep private raw logs and source out of the public dataset. Do not change the site's date only because of conversation.
