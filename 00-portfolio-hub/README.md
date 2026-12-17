# Portfolio Hub (`00-portfolio-hub/`)

## Case Study

### Project Goal & Audience
Provide hiring managers, engineering leads, enterprise documentation directors, and freelance clients with a fast, filterable entry point to evaluate eleven technical writing projects by specialization track without navigating raw repository directories.

### Scope & Ownership
Designed and built the complete zero-dependency static portfolio hub, including semantic HTML5 landmarks, responsive light/dark CSS tokens, URL hash routing, an accessible native `<dialog>` Case Study viewer, author profile configuration (`data/site-config.json`), and the eleven-project manifest (`data/projects.json`).

### Tools & Workflow
Authored in vanilla HTML5, modern CSS (`color-scheme`, `light-dark()`, CSS Grid), and ES2022 JavaScript with zero external frameworks or build bundlers, verified locally over Python `http.server` across desktop and mobile viewports, and deployed via GitHub Actions to GitHub Pages.

### Key Editorial Decisions
Pinned the three flagship samples at the top of the `All (11)` view while hiding that generic strip on deep-linked track views (`#software`, `#enterprise`, `#freelance`) so reviewers immediately see only role-relevant deliverables and two-sentence problem/outcome summaries.

### Deliverable Links
- Hub Entry Pages: [`index.html`](./index.html), [`experience.html`](./experience.html), [`samples.html`](./samples.html), [`404.html`](./404.html)
- Stylesheets: [`css/base.css`](./css/base.css), [`css/about.css`](./css/about.css), [`css/subpages.css`](./css/subpages.css)
- Client Routing & Modal Logic: [`app.js`](./app.js)
- Project Manifest: [`data/projects.json`](./data/projects.json)
- Author & Repository Config: [`data/site-config.json`](./data/site-config.json)

## Local Preview

Run a local static HTTP server from the repository root or directly inside `00-portfolio-hub/`:

```powershell
python -m http.server 8000 --directory 00-portfolio-hub
```

Open `http://127.0.0.1:8000` in a browser, or open deep-linked track views directly:

- `http://127.0.0.1:8000/#all`
- `http://127.0.0.1:8000/#software`
- `http://127.0.0.1:8000/#enterprise`
- `http://127.0.0.1:8000/#freelance`
- `http://127.0.0.1:8000/?preview=all` *(surfaces `"In Progress"` or `"Planned"` entries if present)*

## Synchronization & Verification Scripts

Re-bundle compiled static deliverables from `01-` through `11-` into `deliverables/`, refresh `data/projects.json`, and run the live HTTP 200 and schema QA suite from the repository root:

```powershell
python 00-portfolio-hub/scripts/sync_hub.py
python 00-portfolio-hub/scripts/verify_hub.py
```
