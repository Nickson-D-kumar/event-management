# NEC AA reusable UI components

Nine reusable component groups for the NEC Alumni Association app, built with **Jinja2 + Tailwind CSS v4 + HTMX + Alpine.js + Lucide**.
Nothing loads from a CDN: CSS, JavaScript, the Manrope font and every icon are served from `static/`.

These components do **not** restyle anything. They use the approved design tokens and class conventions of the existing NEC AA UI
(`--color-base/panel/edge/muted/ink/accent`, `--radius-ui: .65rem`, Manrope, the `panel` / `quiet` / `mainButton` / `field` class strings, the `tones` palette).
Styles are scoped under a `.nec-ui` wrapper and Tailwind's global Preflight is **not** included, so adding the stylesheet cannot change an existing page.

| # | Group | File | Docs |
|---|-------|------|------|
| 1 | Dashboard cards | `templates/necaa/cards.html` | [docs/COMPONENTS.md](docs/COMPONENTS.md#1-dashboard-cards) |
| 2 | Navigation & sidebars | `templates/necaa/navigation.html` | [#2](docs/COMPONENTS.md#2-navigation--sidebars) |
| 3 | Data tables | `templates/necaa/tables.html` | [#3](docs/COMPONENTS.md#3-data-tables) |
| 4 | Search & filters | `templates/necaa/filters.html` | [#4](docs/COMPONENTS.md#4-search--filters) |
| 5 | Registration forms | `templates/necaa/forms.html` | [#5](docs/COMPONENTS.md#5-registration-forms) |
| 6 | Calendar & event cards | `templates/necaa/events.html` | [#6](docs/COMPONENTS.md#6-calendar--event-cards) |
| 7 | Modal dialogs | `templates/necaa/modals.html` | [#7](docs/COMPONENTS.md#7-modal-dialogs) |
| 8 | Notifications | `templates/necaa/notifications.html` | [#8](docs/COMPONENTS.md#8-notifications) |
| 9 | User & role management | `templates/necaa/users.html` | [#9](docs/COMPONENTS.md#9-user--role-management) |

## Run the demo

Requirements: Python 3.10+, Node 20+ (Node is only needed to rebuild CSS / refresh vendored assets).

```bash
pip install -r requirements.txt
uvicorn app:app --reload      # http://127.0.0.1:8000  (or: python app.py -> http://127.0.0.1:5000)
```

The built CSS and vendored JS/icons/fonts are already committed under `static/`, so the demo runs without Node.

## Build and maintain assets

```bash
npm install
npm run assets       # copies htmx, alpine, Manrope and the Lucide icons listed in scripts/ICONS.txt into static/
npm run build:css    # Tailwind v4 -> static/css/necaa-components.css   (npm run watch:css while developing)
npm run build        # both
```

Using a new Lucide icon: add its name to `scripts/ICONS.txt`, run `npm run assets`, then `icon("name")` works in any template.
`icon()` raises a clear error if an icon file is missing.

## Tests

```bash
pip install pytest && npm install
npm test             # 7 endpoint tests (pytest) + 25 browser-behaviour checks (Alpine/HTMX in jsdom)
```

## Add the components to the main application

1. **Copy** `templates/necaa/`, `necaa_ui.py`, and `static/js/necaa.js` into the app. Keep the folder name `necaa/` so imports read `{% from "necaa/cards.html" import stat_card %}`.
2. **Register the helpers** once: `from necaa_ui import init_jinja; init_jinja(app.jinja_env, static_prefix="/static")` (FastAPI/Starlette: `init_jinja(templates.env)`).
3. **Styles**. Pick one:
   - *The app already builds Tailwind v4* (recommended): add `@source "../templates/necaa"; @source "../static/js/necaa.js"; @source "../necaa_ui.py";` to its CSS entry. The tokens already exist there; nothing else changes.
   - *Otherwise* include `static/css/necaa-components.css` on pages that use the components.
   Wrap the component area in an element with class `nec-ui` (the approved app root already provides `--radius-ui`; the wrapper supplies it elsewhere).
4. **Scripts**, in this order, all `defer`: `necaa.js`, `htmx.min.js`, `alpine.min.js`. Also add `<meta name="htmx-config" content='{"includeIndicatorStyles": false}'>`.
5. Put `{{ toast_region() }}` once before `</body>`.
6. Replace the demo routes in `app.py` with real queries. Each demo endpoint documents the response the components expect (see docs).

Notes: add your CSRF token to HTMX requests (e.g. `hx-headers` on `<body>`) as you do for other forms. `app.py`/`demo_data.py` are demo-only.
