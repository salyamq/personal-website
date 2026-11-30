# AGENTS.md: instructions for AI coding agents

Read this file first. It is the contract for any AI assistant working in this repository.

## Scope
A static, three-language (Kazakh `kk`, Russian `ru`, English `en`) personal website of Salim
Tokhtobayev, hosted on an InfinityFree free subdomain over HTTPS. Requirements, user stories and
acceptance criteria are in `docs/01-requirements.md` (IDs FR-xx, NFR-xx, US-xx, AC-xx). Do not add
features that are not traced to a requirement there. Out of scope: login, database, CMS, analytics,
cookies, third-party scripts or fonts, paid services.

## Repository map
```
content/{kk,ru,en}.json   all visible text, identical keys in every language
templates/                Jinja2 templates: base.html + one per page + 404.html + root.html
assets/                   styles.css, lang.js, nav.js, contact.js, favicon.svg, .htaccess
build.py                  renders dist/ from content + templates, copies assets, validates content
requirements-dev.txt      pinned build/test dependencies (not deployed)
tests/                    automated checks (see Commands)
docs/                     requirements, privacy review, design, diagrams (.mmd), wireframes, tests
evidence/                 AI exchange log, review notes, screenshots
dist/                     build output, uploaded to InfinityFree htdocs/ (not committed)
```

## Commands
```sh
uv run --with-requirements requirements-dev.txt python build.py      # build dist/ (fails on missing keys, wrong types or forbidden content)
python3 -m http.server -d dist 8000                                  # preview at http://localhost:8000
uv run --with-requirements requirements-dev.txt python tests/run_checks.py [base_url] [--browser firefox]   # browser checks
uv run --with-requirements requirements-dev.txt python -m unittest tests/test_build.py                    # build unit tests
```

## Conventions
- Text never goes into templates; add a key to **all three** content files instead. Keep keys in the same order.
- Semantic HTML, one `h1` per page, `aria-current="page"` on the current nav item, labels on every form field.
- CSS: custom properties in `:root`, mobile-first, no `!important`, no framework.
- JavaScript: plain ES modules-free scripts, no dependencies, progressive enhancement (page works without JS). Never use `innerHTML` with user input.
- Privacy: never add phone numbers, addresses, grades/GPA, student IDs, photos or documents. Facts must come from the owner or his public repositories; do not invent results, numbers or titles.
- Commits: small, imperative subject line, reference requirement IDs when relevant (e.g. `Add contact form validation (FR-09)`).

## Acceptance
A change is done when `build.py` passes, `tests/run_checks.py` passes for the affected acceptance
criteria (AC-01…AC-19), the three languages stay in sync, and `docs/04-testing.md` is updated if a
test result changed.
