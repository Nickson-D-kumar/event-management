# Component reference

All macros are imported per file: `{% from "necaa/<file>.html" import <macro> %}`. Class constants (`UI.panel`, `UI.quiet`, `UI.main_button`, ...) and colour `TONES` come from `necaa_ui.py` and mirror the approved app. Tones: `cyan | violet | green | amber | indigo | red | slate`.

HTMX conventions used everywhere
- Endpoints return **HTML partials**. Validation errors use status **422**, "temporarily unavailable" **503**; `necaa.js` swaps both (other 4xx/5xx show an error toast).
- Server-sent feedback uses the `HX-Trigger` header: `return html, 200, toast_trigger("success", "Saved", "Details")`, and `{"nec:modal-close": "<dialog id>"}` to close a dialog.
- Loading UI: elements with `.nec-ind` show only while the surrounding request runs; `.nec-ind-hide` is the inverse.

---
## 1. Dashboard cards
`cards.html`: `stat_card`, `stat_card_loading`, `stat_card_empty`, `stat_card_error`, `stat_slot`

```jinja
{{ stat_card("Registrations", 486, "Total registrations", "users", "cyan", trend="+12 this week") }}
{{ stat_card("Today's turnout", "64 / 150", "43% checked in", "chart-line", "green", variant="progress", progress=43, status="Live") }}
{{ stat_slot("registrations", "/stats/registrations", "Registrations", refresh=30) }}   {# skeleton, then HTMX loads the card #}
```
- `variant`: `default | accent | progress`. `status` + `status_tone` add a dot indicator. `href` makes the whole card a link.
- Your endpoint renders `stat_slot(key, url, refresh=N, content=<card html>)` (so polling re-arms), or `stat_card_empty(...)` / `stat_card_error(..., retry_attrs='hx-get=...')`.

## 2. Navigation & sidebars
`navigation.html`: `desktop_sidebar`, `mobile_nav`, `nav_items`, `nav_link`, `chapter_link`, `brand`

```jinja
{{ mobile_nav(groups, active="calendar", chapters=chapters, active_chapter="Chennai") }}
<div class="lg:flex">{{ desktop_sidebar(groups, active="calendar", chapters=chapters, active_chapter="Chennai") }}<main>...</main></div>
```
`groups = [{"title": "Workspace", "items": [{"label", "href", "icon", "key", "badge"?}]}]`. The `key` equal to `active` gets the selected style and `aria-current="page"`.
Below `lg` the sidebar becomes a top bar + drawer (Esc / backdrop / close button, focus returns to the opener). Open it from anywhere: `x-data @click="$dispatch('nec-nav-open')"`. For SPA-like nav pass `link_attrs='hx-boost="true"'`.

## 3. Data tables
`tables.html`: `data_table` (wrapper), `table_region` (swappable body), `pagination`, `table_skeleton`, `badge`

```jinja
{% call data_table("alumni", "Alumni directory") %}
  {% call(row) table_region("alumni", columns, rows, hx, sort, dir, page, pages, total, per_page, state, clear_attrs=...) %}
     <a href="mailto:{{ row.email }}">...</a>        {# optional row-actions cell #}
  {% endcall %}
{% endcall %}
```
- `columns`: `{key, label, sortable?, type? (text|user|badge|mono), tones?, sub?, hide? (sm|md|lg), align?}`.
- `hx = {"get": url, "target": "#alumni", "include": "#alumni-filters", "indicator": "#alumni-wrap"}`. Sort buttons and pager send `sort`, `dir`, `page` plus the filter form values.
- `state`: `ok | empty | error`. Loading: a progress bar over the table while a request runs (`aria-busy`/`aria-live` regions); `table_skeleton()` for first paint. Headers carry `aria-sort`; the pager has `aria-current="page"`.

## 4. Search & filters
`filters.html`: `filter_bar`, `filter_chips`, `result_count`

```jinja
{{ filter_bar("event-filters", "/events", "#event-results", filters, request.args, "#event-results", "Search events", "Search...", total, "events") }}
```
- `filters = [{"name": "chapter", "label": "Chapter", "options": ["Chennai", ["dxb", "Dubai"]], "all": "All chapters"}]`.
- A GET form: search is debounced 300 ms, dropdowns fire on change, Enter submits. Combine any number of filters.
- Your endpoint returns the results plus `filter_chips(id, filters, values, oob=True)` and `result_count(id, n, noun, oob=True)` to refresh chips/count out-of-band. **Clear filters** and chip "x" buttons are `data-clear-filter` + `data-clear-form` (works from any empty state too).

## 5. Registration forms
`forms.html`: `form_shell`, `field`, `select_field`, `textarea_field`, `checkbox_field`, `submit_button`, `error_summary`, `form_success`

```jinja
{% call form_shell("register-form", 'hx-post="/register" hx-target="#register-box" hx-swap="innerHTML"') %}
  {{ error_summary(errors, labels) }}
  {{ field("email", "Email address", "email", values.email, errors.email, required=True, help="We send your confirmation here.") }}
  {{ submit_button("Confirm registration", "Registering...") }}
{% endcall %}
```
- Required fields show `*` + `aria-required`; optional ones show "(optional)". Labels, `aria-invalid` and `aria-describedby` (help + error) are wired for you. Pass `id=` when the same field name appears twice on a page.
- Client validation (blur / submit, Constraint Validation API) and server validation write into the same error slot. The submit button disables and shows the loading label during the request. On 422 return the same partial with `errors`; on success return `form_success(...)`.

## 6. Calendar & event cards
`events.html`: `event_card`, `event_grid`, `event_status`, `calendar_month`, `calendar_mini`, `event_empty`

```jinja
{{ calendar_month(calendar_days(2026, 12, events, selected="2026-12-20"), {"month": "/calendar", "day": "/calendar/day/", "target": "#day-events"}) }}
{{ event_grid([(event, event_status_tuple)], compact=True, register_url_for="/events/", prefix="ev-list") }}
```
- Event: `{id, title, short, chapter, type, venue, date (datetime), cap, reg, image, tone}`. Status tuple `(key, label, tone)`, key = `live | open | filling | registered | sold_out | completed`: drives the badge and the action (Register / Registered / Join waitlist).
- The Register button POSTs to `<register_url_for><id>/register?prefix=..&compact=..` and swaps the card (`#<prefix>-<id>`); return the card via `event_card`.
- `calendar_month`: month arrows/Today use `hx.month?month=YYYY-MM` (swap `#cal`); a day tile loads `hx.day + ISO date` into `hx.target`. `calendar_mini` is the compact dashboard widget.

## 7. Modal dialogs
`modals.html`: `modal`, `confirm_dialog`, `form_modal`, `modal_button`, `modal_trigger_attrs`

```jinja
{{ modal_button("remove", "Remove alumnus", "danger", "trash-2") }}
{{ confirm_dialog("remove", "Remove Meera Pillai?", "This cannot be undone.", "Remove", "danger", 'hx-delete="/alumni/5" hx-swap="none"') }}
{{ modal_button("invite-user", "Invite a user", "primary") }}
{{ form_modal("invite-user", "Invite a user", "/modal/invite") }}    {# form fetched on every open #}
{% set body %}...{% endset %}{{ modal("details", "Title", body, footer_html, size="md") }}
```
Native `<dialog>`: Esc, backdrop click and any `[data-modal-close]` close it; focus is trapped and restored by the browser. Open with `$dispatch('nec-modal-open', 'id')`; close from the server with `HX-Trigger: {"nec:modal-close": "id"}`. Sizes `sm | md | lg`; width is `calc(100% - 2rem)` on phones and body scrolls inside `85dvh`.

## 8. Notifications
`notifications.html`: `alert`, `toast_region`

```jinja
{{ alert("warning", "Seats are almost gone", "Only 12 left.", dismissible=True) }}
{{ toast_region() }}                                  {# once, before </body> #}
```
Toasts: `window.necToast("success", "Saved", "Details")` · Alpine `$store.toasts.add({type, title, message, timeout})` · server `toast_trigger(...)`. Types `success | error | warning | info`; max 4 visible; success/info auto-dismiss after 5 s, error/warning after 8 s; hover/focus pauses; each has a dismiss button. Errors/warnings use `role="alert"`, others `role="status"`. Network and 5xx failures raise an error toast automatically.

## 9. User & role management
`users.html`: `user_card`, `role_badge`, `status_indicator`, `avatar`, `permission_list`, `locked_notice`

```jinja
{{ user_card(user, ROLES, current_user, "/users/" ~ user.id ~ "/role", manage_modal="perm-modal") }}
{{ role_badge("organizer", "Event Organizer") }}   {{ status_indicator("pending", style="badge") }}
{{ permission_list(user, PERMISSIONS, "/users/" ~ user.id ~ "/permissions/", editable=can(current_user, "users.manage")) }}
{% if can(current_user, "users.manage") %}...{% endif %}
```
- User: `{id, name, email, role, status (active|pending|suspended|inactive), chapter, last_active, permissions: set}`. Roles map to tones in `ROLE_TONES`, statuses in `STATUS_TONES` (`necaa_ui.py`).
- Permission-aware: controls the viewer may not use stay visible but locked (`locked_notice`, disabled switches with a lock icon). **The server must still enforce permissions**; the demo returns 403.
- Role select (`hx-put`) re-renders the card and its permission list out-of-band. Switches are `role="switch"` with `aria-checked`.
