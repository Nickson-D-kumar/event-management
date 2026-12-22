"""Jinja2 helpers for the NEC AA component library.

Register once on any Flask / Jinja2 environment:

    from necaa_ui import init_jinja
    init_jinja(app.jinja_env)            # Flask:  app.jinja_env
    init_jinja(templates.env)            # Starlette/FastAPI: Jinja2Templates(...).env

This adds the globals `icon()`, `TONES`, `ROLE_TONES`, `STATUS_TONES`, `can()` and `toast_trigger()`.
Tailwind scans this file (see assets/css/input.css), so every class string kept here is generated.
"""
from __future__ import annotations

import json
import re
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from markupsafe import Markup, escape

ICON_DIR = Path(__file__).parent / "static" / "icons"

# Colour tones. Copied from the approved app (`tones` in App.tsx), plus red/slate for errors and neutral states.
TONES = {
    "cyan":   {"soft": "bg-sky-100 text-sky-900",         "solid": "bg-sky-600",     "border": "border-l-sky-600",     "dot": "bg-sky-600",     "bar": "bg-sky-600"},
    "violet": {"soft": "bg-violet-100 text-violet-900",   "solid": "bg-violet-600",  "border": "border-l-violet-600",  "dot": "bg-violet-600",  "bar": "bg-violet-600"},
    "green":  {"soft": "bg-emerald-100 text-emerald-900", "solid": "bg-emerald-600", "border": "border-l-emerald-600", "dot": "bg-emerald-600", "bar": "bg-emerald-600"},
    "amber":  {"soft": "bg-amber-100 text-amber-900",     "solid": "bg-amber-600",   "border": "border-l-amber-600",   "dot": "bg-amber-600",   "bar": "bg-amber-600"},
    "indigo": {"soft": "bg-indigo-100 text-indigo-900",   "solid": "bg-indigo-600",  "border": "border-l-indigo-600",  "dot": "bg-indigo-600",  "bar": "bg-indigo-600"},
    "red":    {"soft": "bg-red-100 text-red-900",         "solid": "bg-red-600",     "border": "border-l-red-600",     "dot": "bg-red-600",     "bar": "bg-red-600"},
    "slate":  {"soft": "bg-slate-100 text-slate-800",     "solid": "bg-slate-500",   "border": "border-l-slate-500",   "dot": "bg-slate-500",   "bar": "bg-slate-500"},
}
# Class strings copied from the approved app (`panel`, `quiet`, `selectedControl`, `infoBanner`, `mainButton`, `field`, `eyebrow`).
# `ghost` / `danger` are the only additions: same size, radius and tokens as `mainButton`, so they sit beside it consistently.
UI = {
    "panel": "min-w-0 rounded-[var(--radius-ui)] border border-edge bg-panel",
    "quiet": "inline-flex min-h-11 items-center justify-center gap-2 rounded-[var(--radius-ui)] px-3 font-medium text-muted hover:bg-indigo-50 hover:text-ink",
    "selected": "bg-indigo-100 text-indigo-900! hover:bg-indigo-100",
    "info_banner": "rounded-lg border border-cyan-200 bg-cyan-50 p-3 text-cyan-950",
    "main_button": "inline-flex min-h-11 items-center justify-center gap-2 rounded-[var(--radius-ui)] bg-accent px-4 font-bold text-white hover:brightness-110 disabled:opacity-60",
    "ghost": "inline-flex min-h-11 items-center justify-center gap-2 rounded-[var(--radius-ui)] border border-edge bg-panel px-3 font-semibold text-ink hover:bg-indigo-50 disabled:opacity-60",
    "danger": "inline-flex min-h-11 items-center justify-center gap-2 rounded-[var(--radius-ui)] bg-red-700 px-4 font-bold text-white hover:brightness-110 disabled:opacity-60",
    "field": "min-h-11 min-w-0 w-full rounded-[var(--radius-ui)] border border-edge bg-base px-3 text-ink placeholder:text-muted aria-invalid:border-red-600 aria-invalid:bg-red-50",
    "eyebrow": "text-xs font-bold tracking-[.16em] uppercase text-muted",
}
TONE_HEX = {"cyan": "#0284c7", "violet": "#7c3aed", "green": "#059669", "amber": "#d97706", "indigo": "#4f46e5", "red": "#dc2626", "slate": "#64748b"}
BANNERS = {"cyan": "from-sky-50 to-indigo-100", "violet": "from-violet-50 to-indigo-100", "green": "from-emerald-50 to-teal-100", "amber": "from-amber-50 to-orange-100", "indigo": "from-indigo-50 to-violet-100", "red": "from-red-50 to-orange-100", "slate": "from-slate-50 to-slate-100"}

ROLE_TONES = {"super_admin": "violet", "admin": "indigo", "organizer": "cyan", "volunteer": "green", "member": "slate"}
STATUS_TONES = {"active": "green", "pending": "amber", "suspended": "red", "inactive": "slate"}

# Feedback banners / toasts. `info` re-uses the approved `infoBanner` look (cyan).
ALERTS = {
    "success": {"box": "border-emerald-200 bg-emerald-50 text-emerald-950", "icon": "circle-check",    "iconcls": "text-emerald-700", "role": "status"},
    "error":   {"box": "border-red-200 bg-red-50 text-red-950",             "icon": "circle-alert",    "iconcls": "text-red-700",     "role": "alert"},
    "warning": {"box": "border-amber-200 bg-amber-50 text-amber-950",       "icon": "triangle-alert",  "iconcls": "text-amber-700",   "role": "alert"},
    "info":    {"box": "border-cyan-200 bg-cyan-50 text-cyan-950",          "icon": "info",            "iconcls": "text-cyan-700",    "role": "status"},
}


@lru_cache(maxsize=None)
def _svg(name: str) -> str:
    path = ICON_DIR / f"{name}.svg"
    if not path.exists():
        raise FileNotFoundError(f"Lucide icon '{name}' is not in static/icons. Add it to scripts/ICONS.txt and run `npm run assets`.")
    return re.sub(r"<!--.*?-->\s*", "", path.read_text(), flags=re.S)


def icon(name: str, size: int = 16, cls: str = "", label: str | None = None) -> Markup:
    """Inline a local Lucide SVG. Decorative by default; pass `label` to expose it to screen readers."""
    svg = _svg(name)
    svg = re.sub(r'width="\d+"', f'width="{size}"', svg, count=1)
    svg = re.sub(r'height="\d+"', f'height="{size}"', svg, count=1)
    svg = re.sub(r'class="[^"]*"', f'class="lucide lucide-{name} shrink-0 {escape(cls)}"', svg, count=1)
    a11y = f'role="img" aria-label="{escape(label)}"' if label else 'aria-hidden="true" focusable="false"'
    return Markup(svg.replace("<svg", f"<svg {a11y}", 1))


def can(user: dict | None, permission: str) -> bool:
    """Permission check used by templates, e.g. {% if can(current_user, 'users.manage') %}."""
    return bool(user) and permission in user.get("permissions", set())


def toast_trigger(kind: str, title: str, message: str = "", **extra) -> dict:
    """Headers that make the browser show a toast after an HTMX response: `return html, 200, toast_trigger(...)`."""
    return {"HX-Trigger": json.dumps({"nec:toast": {"type": kind, "title": title, "message": message, **extra}})}


def calendar_days(year: int, month: int, events: list[dict], selected: str = "", today: date | None = None) -> dict:
    """Month grid (Mon-first) for `calendar_month`. Each event needs `date` (datetime) and `id`."""
    today = today or date.today()
    first = date(year, month, 1)
    start = first - timedelta(days=first.weekday())
    last = date(year + (month == 12), month % 12 + 1, 1) - timedelta(days=1)
    n = ((last - start).days // 7 + 1) * 7
    by_day: dict[str, list] = {}
    for e in events:
        by_day.setdefault(e["date"].date().isoformat(), []).append(e)
    days = []
    for i in range(n):
        d = start + timedelta(days=i)
        iso = d.isoformat()
        days.append({"date": d, "iso": iso, "num": d.day, "in_month": d.month == month, "is_today": d == today, "is_past": d < today,
                     "is_weekend": d.weekday() >= 5, "is_selected": iso == selected, "events": by_day.get(iso, [])})
    prev_m, next_m = (date(year - (month == 1), (month - 2) % 12 + 1, 1), date(year + (month == 12), month % 12 + 1, 1))
    return {"days": days, "title": first.strftime("%B"), "year": year, "prev": prev_m.strftime("%Y-%m"), "next": next_m.strftime("%Y-%m"), "this": first.strftime("%Y-%m")}


def init_jinja(env, static_prefix: str = "/static") -> None:
    """`static_prefix` is where static/ is served from (Flask: url_for('static', filename='') without the trailing slash)."""
    env.globals.update(icon=icon, can=can, UI=UI, TONES=TONES, TONE_HEX=TONE_HEX, BANNERS=BANNERS, ROLE_TONES=ROLE_TONES, STATUS_TONES=STATUS_TONES,
                       ALERTS=ALERTS, calendar_days=calendar_days, static_url=lambda p: f"{static_prefix.rstrip('/')}/{p}")
