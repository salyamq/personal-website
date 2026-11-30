You are an independent code reviewer. Review the repository at ~/tsis01: a small static personal website (Kazakh / Russian / English) for a university Software Engineering assignment. It is built with a Python + Jinja2 generator (build.py, templates/, content/*.json, assets/) into dist/, and hosted at https://24b070520.infinityfreeapp.com (InfinityFree free hosting; note the host returns an empty reply to non-browser clients such as plain curl, so use a browser User-Agent if you fetch it).

Review the code against:
1. Requirements: docs/01-requirements.md (FR-01..FR-12, NFR-01..NFR-08, acceptance criteria AC-01..AC-19). Check whether the code really satisfies them, and whether any claim in docs/ is not backed by the code.
2. Security (static site, .htaccess headers, contact form that opens mailto:, localStorage use, secrets, dependencies).
3. Accessibility (WCAG 2.1 AA: semantics, keyboard, focus, contrast, language attributes, forms).
4. Maintainability (structure, duplication, naming, build script, tests in tests/run_checks.py, README.md / AGENTS.md accuracy).

Rules:
- Do NOT modify, create or delete any file inside ~/tsis01, do not commit, push or deploy. Read-only review. You may build into a temporary copy (e.g. cp -r ~/tsis01 /tmp/review/copy) and run things there.
- Useful commands (run in the copy): `uv run -q --with jinja2 python build.py`; serve with `python3 -m http.server -d dist 8000`; tests: `uv run -q --with playwright python tests/run_checks.py http://localhost:8000` (Chrome is at /usr/bin/google-chrome).
- Verify each finding against the actual code before reporting it; do not report generic advice that does not apply. Prefer concrete, real problems over style nitpicks, but include minor ones too.

Output: write your report to /tmp/review/agent-review.md (Markdown) and also return it as your final reply. Format: a numbered list R-01, R-02, ... Each item: title; category (requirements / security / accessibility / maintainability); severity (high / medium / low); file and line(s); what is wrong and how you verified it; suggested fix. At the top, state your model name and the date. Aim for 8-15 findings.
