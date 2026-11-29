# Current site contract

The November 29, 2026 site has `index.html`, `benchmarks.html`, `showcase.html`, `report.html`, `devlog.html`, `style.css`, `site.js`, `data.json`, generated `data.js`, `build.py`, `README.md` and immutable `report-2026-11-29.html`.

Current data keys:
- `updated`: ISO date; `stage`: readable current stage.
- `models`: array of `{name, runs: [{name, pp, tg, note}]}`. `pp` and `tg` are positive finite tokens/sec; current UI assumes a comparable PP/TG pair per row. Do not add a row with missing data; store partial measurements separately or extend the UI and schema deliberately. Notes must identify PP/TG workloads and settings. Preserve old rows unless correcting evidence-backed errors.
- `memory`: `before`, `after` (GPU weight residency percentages), `host_before`, `host_after` (MiB of model weights on host).
- `milestones`: array of `{version, title, text, status}`; last entry is displayed as latest by current UI.

Optional additional fields: `evidence`, `known_issues`, `targets`, `validation`, `hardware`, `changelog`. Adding fields alone does not display them; update the renderer to use them when needed. If changing the schema, update build and validator together. Do not replace the existing report with a blank template.

Build with the site's own `build.py`. It emits `window.ODDLY_DATA = ...;` into `data.js`, enabling offline use. Validate all five pages load shared data and have working relative navigation. Preserve dated archives. No server required for current site.

Devlog schema: `devlog` is an array in chronological order, each entry containing `id`, `date`, `version`, `title`, `status`, `summary`, `problem`, `decision`, `result`, `limitations`, `next`, `evidence` (array of source labels), and `diagram` (array of at least two plain-text steps). See `devlog.md`. All live navigation links to `devlog.html`; each entry has a stable fragment URL.

## Required interactive visual and roadmap snapshot (v3)
Every material Devlog update must include at least one useful interactive visual, preferably an accessible slider or selectable comparison, plus a dated development roadmap snapshot. Use entry-local data, not live global values that rewrite history. Reuse the chat's user-visible engineering diagrams and decision explanations; recreate controls as offline HTML/CSS/JS, not screenshots. Label measured values, estimates and targets; show formula, units, assumptions and source notes. If no measured data exists, use an explicitly conceptual control rather than inventing measurements. Preserve previous snapshots; mark reconstructed history and retrospective plans. Update the latest article's roadmap on each new material update by appending a new entry, not rewriting older snapshots.
Schema: each entry has `interactive` with title, unit, min, max, step, default, kind (`time`, `lookup`, `coverage`, `multiply`), series (label and value, array for lookup), note, and optional `labels` (one human-readable choice for each integer slider position); and `roadmap` with version, title, status (`Complete`, `In progress`, `Planned`, `Blocked`), plus `roadmap_note`. Check controls with keyboard, verify arithmetic and boundary values, reduced motion, historical isolation and statuses. Report skipped browser checks.
