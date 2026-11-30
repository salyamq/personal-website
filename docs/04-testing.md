# 4. Testing, security and quality (iteration 2, test round 1)

Date: 2026-11-30, 17:00–18:00 Asia/Almaty. Build under test: `main` at the commit that added this
file. The deployed site is the `deploy` branch (3783ceb), the same build.

## 4.1 Environment and tools

| Item | Value |
|------|-------|
| Local target | `dist/` served by `python3 -m http.server -d dist 8000` |
| Deployed target | https://24b070520.infinityfreeapp.com (InfinityFree free plan) |
| Browsers | Google Chrome 158 (system install) and Firefox 159 (Playwright build), headless |
| Test runner | `tests/run_checks.py`, Playwright for Python 1.65 |
| Accessibility engine | axe-core 4.10.2 (`tests/vendor/axe.min.js`, MPL-2.0), rules wcag2a, wcag2aa, wcag21a, wcag21aa, best-practice |
| Performance / SEO | Lighthouse 12.8 (mobile and desktop presets) |
| Raw results | `tests/results/*.json`, Lighthouse reports in `tests/results/lighthouse/` |

Command: `uv run --with playwright python tests/run_checks.py <base-url> --browser chromium|firefox`.

## 4.2 Automated checks (23 checks, 4 runs)

| ID | What it checks | Local Chrome | Local Firefox | Deployed Chrome | Deployed Firefox |
|----|----------------|:--:|:--:|:--:|:--:|
| T01 | Navigation on all 18 pages links the 6 pages in order, translated labels, `aria-current` on the current page | PASS | PASS | PASS | PASS |
| T02 | Language selector opens the same page in the chosen language (6 pages × 3 × 3 = 54 switches) | PASS | PASS | PASS | PASS |
| T03 | Root page: saved choice wins, else browser language (kk/ru/en, de→en), links work without JS | PASS | PASS | PASS | PASS |
| T04 | `lang`, UTF-8, translated `<title>` and description, one `h1`, hreflang alternates, unique titles | PASS | PASS | PASS | PASS |
| T05 | No sentence from another language appears on a page | PASS | PASS | PASS | PASS |
| T06 | No horizontal scroll at 360 / 768 / 1366 px; tap targets ≥ 44 px on phones | **FAIL** (D-01) | **FAIL** (D-01) | **FAIL** (D-01) | **FAIL** (D-01) |
| T07 | Mobile menu: opens, `aria-expanded`, Escape closes, link navigates | PASS | PASS | PASS | PASS |
| T08 | Name, programme line and introduction visible without scrolling at 1366×768 | PASS | PASS | PASS | PASS |
| T09 | Education: KBTU, SITE, programme, year, school, all subjects | PASS | PASS | PASS | PASS |
| T10 | Privacy scan of rendered text: no grades, GPA, phone, 12-digit IDs, photos, placeholders, cookies | PASS | PASS | PASS | PASS |
| T11 | All internal links and assets (24) and external links (13) return 200 | PASS | PASS | PASS | PASS* |
| T12 | Activities: every achievement, activity and hobby is shown | PASS | PASS | PASS | PASS |
| T13 | Form: empty and invalid input rejected with messages in the page language, `aria-invalid`, focus on first error, input never rendered as HTML | PASS | PASS | PASS | PASS |
| T14 | Valid form: success note; Chrome also verifies the `mailto:` URL (owner address, encoded subject/body); no POST to any server | PASS | PASS* | PASS | PASS |
| T15 | Footer privacy link on every page, statement heading in the page language | PASS | PASS | PASS | PASS |
| T16 | First Tab focuses "skip to content"; Enter moves focus to `main`; every focused control has a visible outline | PASS | PASS | PASS | PASS |
| T17 | axe-core on 18 pages + 404 at 1366 and 360 px: 0 serious/critical (also 0 minor) | PASS | PASS | PASS* | PASS* |
| T18 | Unknown URL → status 404 and the three-language 404 page | PASS (content only) | PASS (content only) | PASS | PASS |
| T19 | `http://` → 301 → `https://`, valid certificate, CSP / nosniff / Referrer-Policy / X-Frame-Options headers | SKIP (local) | SKIP (local) | PASS | PASS |
| T20 | Each page with its CSS and JS under 100 KB | PASS (26.3 KB max) | PASS (29.6 KB) | PASS (25.9 KB) | PASS (25.9 KB) |
| T21 | No third-party requests, no JavaScript errors | PASS | PASS | PASS | PASS |
| T22 | With JavaScript disabled: navigation visible, no useless menu button, content present | PASS | PASS | PASS | PASS |
| T23 | Entrance animation only when `prefers-reduced-motion` allows it | PASS | PASS | PASS | PASS |

\* passed after a test-harness fix described in 4.5 (the site was not changed).

### Lighthouse

| Page | Target | Performance | Accessibility | Best practices | SEO |
|------|--------|:--:|:--:|:--:|:--:|
| /en/index.html | local, mobile | 100 | 100 | 100 | 90 (D-02) |
| /kk/projects.html | local, mobile | 100 | 100 | 100 | 90 (D-02) |
| /kk/index.html | deployed, mobile (FCP 1.3 s) | 100 | 100 | 100 | 90 (D-02) |
| /kk/index.html | deployed, desktop (FCP 0.4 s) | 100 | 100 | 100 | 90 (D-02) |

### Manual checks by the developer

| ID | Check | Result |
|----|-------|--------|
| M01 | Kazakh letters (ә ғ қ ң ө ұ ү һ і) on the deployed site, desktop and phone screenshots (`evidence/screenshots/deployed/`) | PASS |
| M02 | Keyboard order on a 360 px screen: skip link → brand → … | **FAIL** (D-03) |
| M03 | Visual review of the open mobile menu | **FAIL** (D-04) |
| M04 | Owner read all KK / RU / EN texts (2026-11-30) | PASS, no changes requested |
| M05 | Manual user test with another person on a phone | Pending (iteration 2) |

## 4.3 Requirements traceability (AC → test → result)

Result column summarises all runs; "deployed" means verified on the public HTTPS site.

| AC | Requirement(s) | Test(s) | Result |
|----|----------------|---------|--------|
| AC-01 | FR-01 | T08 | Pass (local + deployed, Chrome + Firefox) |
| AC-02 | FR-01, NFR-02 | T01 | Pass |
| AC-03 | FR-02 | T02 | Pass |
| AC-04 | FR-03 | T03 | Pass |
| AC-05 | FR-02, NFR-08 | T04, T05, M01 | Pass (Lighthouse flags hreflang format, see D-02) |
| AC-06 | NFR-01 | T06 | **Fail**: no overflow at any width, but one tap target is 32 px wide (D-01) |
| AC-07 | FR-12 | T07, M03 | Pass functionally; visual defect D-04 |
| AC-08 | FR-04 | T09 | Pass |
| AC-09 | FR-05, NFR-04 | T10, build check in `build.py` | Pass |
| AC-10 | FR-06 | T11 | Pass |
| AC-11 | FR-07 | T12 | Pass |
| AC-12 | FR-09 | T13 | Pass |
| AC-13 | FR-09, NFR-04 | T14 | Pass |
| AC-14 | FR-10 | T15 | Pass |
| AC-15 | NFR-03 | T16, M02 | **Partly**: skip link and visible focus pass; focus order on phones fails (D-03) |
| AC-16 | NFR-03 | T17, Lighthouse accessibility 100 | Pass |
| AC-17 | FR-11 | T18 | Pass (status 404 verified on the deployed site) |
| AC-18 | NFR-05 | T19 | Pass (deployed) |
| AC-19 | NFR-06 | T20, Lighthouse performance 100 | Pass |
| — | NFR-04, NFR-05 (no third parties, no JS errors) | T21 | Pass |
| — | FR-03, NFR-03 (progressive enhancement) | T22 | Pass |
| — | NFR-03 (reduced motion) | T23 | Pass |

## 4.4 Defects found (not fixed yet)

| ID | Found by | Severity | Description | Affects |
|----|----------|----------|-------------|---------|
| D-01 | T06 (all 4 runs) | Low | On screens narrower than 480 px the brand link in the header shows only the "ST" mark and is 32 × 44 px, below the 44 × 44 px tap-target minimum of NFR-01. | AC-06, NFR-01 |
| D-02 | Lighthouse SEO (all runs) | Low | `<link rel="alternate" hreflang>` uses relative URLs (`../kk/index.html`, x-default `../`). Lighthouse and search engines require fully-qualified URLs, so the language alternates are ignored. | AC-05, NFR-08 |
| D-03 | Manual keyboard test M02 | Medium | On phones the menu button is shown to the right of the language selector (CSS `order`), but in the HTML it comes first, so Tab focuses the menu button before the language links: focus order does not follow the visual order (WCAG 2.4.3). | AC-15, NFR-03 |
| D-04 | Manual review M03 | Low | When the mobile menu is open, the button still shows the "≡" icon; only the hidden text label changes, so sighted users get no visual cue that the same button closes the menu. | AC-07, FR-12 |

## 4.5 Test-harness problems found and fixed (site unchanged)

| ID | Symptom | Cause | Fix in `tests/run_checks.py` |
|----|---------|-------|------------------------------|
| H-1 | T14 failed in Firefox for the 2nd and 3rd language | Headless Firefox has no mail application; after one `mailto:` attempt the tab stops receiving clicks (verified: no `click` or `submit` event reached the page). A fresh tab works. | Firefox uses a new tab per language |
| H-2 | T17 crashed on the deployed site: axe-core injection blocked | The site's own Content-Security-Policy (`script-src 'self'`) blocks injected inline scripts — evidence that the CSP works | The axe test context uses `bypass_csp` |
| H-3 | T11 in Firefox (deployed) reported `favicon.svg` as failed | Firefox requests the favicon after `load`; the next navigation aborted it. A direct request returns 200 `image/svg+xml`. | Aborted requests are ignored; every asset is requested directly |
| H-4 | T20 crashed | Playwright rejected a bound built-in method as an event handler | Use a lambda |

## 4.6 Security and dependability review

| Area | Status | Evidence |
|------|--------|----------|
| HTTPS | HTTP → 301 → HTTPS; certificate valid | T19 |
| Security headers | CSP `default-src 'self'`, `frame-ancestors 'none'`, nosniff, Referrer-Policy, X-Frame-Options, Permissions-Policy are served | T19, H-2 |
| Input validation | Client-side validation of length and e-mail format; input only read with `.value` and written with `textContent`; HTML injection attempt not rendered | T13 |
| Secrets | No credentials in the repository; hosting and FTP passwords never shared with the AI or committed; contact e-mail is intentionally public | `git grep` for "password", "ftp", "token" returns only documentation text |
| Authentication | Not used (exclusion in 1.6) — no private content exists | — |
| Graceful failure | Site works without JavaScript (T22); localStorage errors caught in `lang.js`; custom 404 (T18); form shows the address as plain text if no mail app opens | T18, T22 |
| Backup | Full source and history on GitHub (`main`), exact uploaded files on the `deploy` branch; local copy on the developer machine | Repository |
| Hosting limitation | InfinityFree returns an empty reply to non-browser clients (e.g. `curl` without a browser User-Agent), so simple link checkers fail; tests use a real browser | 4.1 |
