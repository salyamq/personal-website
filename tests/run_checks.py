"""Automated acceptance checks for the personal website (T6).

Usage:
    uv run --with-requirements requirements-dev.txt python tests/run_checks.py [BASE_URL] [--browser chromium|firefox] [--only T01 ...]

BASE_URL defaults to http://localhost:8000 (serve dist/ with `python3 -m http.server -d dist 8000`).
Each check maps to acceptance criteria in docs/01-requirements.md. Results are printed and saved to
tests/results/<target>-<browser>.json. Exit code 1 if any check fails.

Notes
- InfinityFree answers non-browser clients with an empty reply, so every HTTP request here is made
  through the browser (Playwright) or with a browser User-Agent.
- The contact form opens a `mailto:` URL. In Chromium the URL is captured through the DevTools
  protocol; Firefox only checks the on-page result.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["kk", "ru", "en"]
PAGES = ["index", "education", "projects", "activities", "plans", "contact"]
CONTENT = {lang: json.loads((ROOT / "content" / f"{lang}.json").read_text(encoding="utf-8")) for lang in LANGS}
AXE = (ROOT / "tests" / "vendor" / "axe.min.js").read_text(encoding="utf-8")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
OWNER_EMAIL = "salim09291610@gmail.com"

FORBIDDEN = {
    "phone": re.compile(r"(\+7|8)[\s(-]*7\d{2}[\s)-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}"),
    "GPA": re.compile(r"\bGPA\b", re.I),
    "numeric grade": re.compile(r"\b\d{2}[.,]\d{1,2}\s*(/\s*100|%)"),
    "letter grade": re.compile(r"\b(grade|оценка|баға)\s*:?\s*[ABCDF][+-]?\b", re.I),
    "IIN / student id": re.compile(r"\b\d{12}\b"),
    "placeholder": re.compile(r"lorem ipsum|\bTODO\b|\bTBD\b|example\.com", re.I),
}


def url(base: str, lang: str, page: str) -> str:
    return f"{base}/{lang}/{page}.html"


def strings(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, str):
        yield value


class Runner:
    def __init__(self, base: str, browser_name: str, pw):
        self.base = base.rstrip("/")
        self.browser_name = browser_name
        self.deployed = not urlparse(self.base).hostname in ("localhost", "127.0.0.1")
        launcher = getattr(pw, browser_name)
        # Chromium: use an installed Google Chrome (CHROME_PATH or /usr/bin/google-chrome) when present,
        # otherwise the browser installed by `playwright install chromium`. Firefox: `playwright install firefox`.
        kwargs = {}
        chrome = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")
        if browser_name == "chromium" and Path(chrome).exists():
            kwargs = {"executable_path": chrome, "args": ["--no-sandbox"]}
        self.browser = launcher.launch(**kwargs)
        self.results = []

    def context(self, **kw):
        kw.setdefault("viewport", {"width": 1366, "height": 768})
        kw.setdefault("reduced_motion", "reduce")
        if self.browser_name == "firefox":
            kw.pop("is_mobile", None)
        return self.browser.new_context(**kw)

    def goto(self, page: Page, target: str):
        response = None
        for attempt in range(3):  # free hosting sometimes drops a connection
            try:
                response = page.goto(target, wait_until="load", timeout=30000)
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2)
        return response

    def record(self, tid, name, acs, ok, details):
        status = "PASS" if ok else "FAIL"
        self.results.append({"id": tid, "name": name, "ac": acs, "status": status, "details": details})
        print(f"[{status}] {tid} {name} ({', '.join(acs)})")
        if not ok:
            for line in details[:12]:
                print("        -", line)

    def skip(self, tid, name, acs, why):
        self.results.append({"id": tid, "name": name, "ac": acs, "status": "SKIP", "details": [why]})
        print(f"[SKIP] {tid} {name}: {why}")

    # ------------------------------------------------------------------ checks

    def t01_navigation(self):
        # Desktop viewport: the navigation bar is visible, so every page is one click away (NFR-02).
        ctx = self.context(viewport={"width": 1366, "height": 768}); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            for page in PAGES:
                self.goto(pg, url(self.base, lang, page))
                links = pg.eval_on_selector_all("#site-nav a", "els => els.map(a => [a.getAttribute('href'), a.getAttribute('aria-current')])")
                hrefs = [h for h, _ in links]
                if hrefs != [f"{p}.html" for p in PAGES]:
                    problems.append(f"{lang}/{page}: nav links {hrefs}")
                current = [h for h, c in links if c == "page"]
                if current != [f"{page}.html"]:
                    problems.append(f"{lang}/{page}: aria-current on {current}")
                labels = pg.eval_on_selector_all("#site-nav a", "els => els.map(a => a.textContent.trim())")
                if labels != [CONTENT[lang]["ui"]["nav"][p] for p in PAGES]:
                    problems.append(f"{lang}/{page}: nav labels {labels}")
        ctx.close()
        self.record("T01", "Desktop navigation on every page links all 6 pages (1 click), marks current", ["AC-02", "NFR-02"], not problems, problems)

    def t02_language_switch(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            for page in PAGES:
                for target in LANGS:
                    self.goto(pg, url(self.base, lang, page))
                    pg.click(f'.lang-switch a[data-lang="{target}"]')
                    pg.wait_for_load_state("load")
                    if not pg.url.endswith(f"/{target}/{page}.html"):
                        problems.append(f"{lang}/{page} -> {target}: landed on {pg.url}")
                    elif pg.evaluate("document.documentElement.lang") != target:
                        problems.append(f"{lang}/{page} -> {target}: lang attribute wrong")
        ctx.close()
        self.record("T02", "Language switch keeps the same page (6 pages x 3 x 3)", ["AC-03"], not problems, problems)

    def t03_root_language(self):
        problems = []
        for locale, expected in [("kk-KZ", "kk"), ("ru-RU", "ru"), ("en-US", "en"), ("de-DE", "en")]:
            ctx = self.context(locale=locale); pg = ctx.new_page()
            self.goto(pg, self.base + "/"); pg.wait_for_url(re.compile(r"/(kk|ru|en)/index\.html$"), timeout=10000)
            if not pg.url.endswith(f"/{expected}/index.html"):
                problems.append(f"browser {locale}: root opened {pg.url}, expected {expected}")
            ctx.close()
        ctx = self.context(locale="en-US"); pg = ctx.new_page()
        self.goto(pg, url(self.base, "en", "projects"))
        pg.click('.lang-switch a[data-lang="ru"]'); pg.wait_for_load_state("load")
        self.goto(pg, self.base + "/"); pg.wait_for_url(re.compile(r"/(kk|ru|en)/index\.html$"), timeout=10000)
        if not pg.url.endswith("/ru/index.html"):
            problems.append(f"saved choice ru ignored: root opened {pg.url}")
        self.goto(pg, url(self.base, "kk", "contact"))  # deep link is not a choice (R-05)
        self.goto(pg, self.base + "/"); pg.wait_for_url(re.compile(r"/(kk|ru|en)/index\.html$"), timeout=10000)
        if not pg.url.endswith("/ru/index.html"):
            problems.append(f"a deep link to /kk/ overwrote the saved choice ru: root opened {pg.url}")
        ctx.close()
        ctx = self.context(java_script_enabled=False); pg = ctx.new_page()
        self.goto(pg, self.base + "/")
        choices = pg.eval_on_selector_all(".chooser-list a", "els => els.map(a => a.getAttribute('href'))")
        if choices != ["kk/index.html", "ru/index.html", "en/index.html"]:
            problems.append(f"no-JS root choices {choices}")
        ctx.close()
        self.record("T03", "Root opens saved choice, else browser language, else English; works without JS", ["AC-04"], not problems, problems)

    def t04_metadata(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []; titles = set()
        for lang in LANGS:
            for page in PAGES:
                self.goto(pg, url(self.base, lang, page))
                info = pg.evaluate("""() => ({
                    lang: document.documentElement.lang,
                    charset: document.characterSet,
                    title: document.title,
                    desc: (document.querySelector('meta[name=description]') || {}).content,
                    alts: [...document.querySelectorAll('link[rel=alternate][hreflang]')].map(l => [l.hreflang, l.href]),
                    h1: document.querySelectorAll('h1').length })""")
                meta = CONTENT[lang]["meta"][page]
                if info["lang"] != lang: problems.append(f"{lang}/{page}: lang={info['lang']}")
                if info["charset"].upper() != "UTF-8": problems.append(f"{lang}/{page}: charset {info['charset']}")
                if info["title"] != meta["title"]: problems.append(f"{lang}/{page}: title {info['title']!r}")
                if info["desc"] != meta["description"]: problems.append(f"{lang}/{page}: description mismatch")
                if info["h1"] != 1: problems.append(f"{lang}/{page}: {info['h1']} h1 elements")
                titles.add(info["title"])
                raw = pg.eval_on_selector_all('link[rel=alternate][hreflang]', "els => els.map(l => l.getAttribute('href'))")
                for href in raw:
                    if not href.startswith("https://"):
                        problems.append(f"{lang}/{page}: hreflang href not absolute: {href}")
                alts = dict(info["alts"])
                for other in LANGS:
                    if not alts.get(other, "").endswith(f"/{other}/{page}.html"):
                        problems.append(f"{lang}/{page}: hreflang {other} -> {alts.get(other)}")
                if "x-default" not in alts:
                    problems.append(f"{lang}/{page}: no x-default")
        if len(titles) != len(LANGS) * len(PAGES):
            problems.append("page titles are not unique")
        ctx.close()
        self.record("T04", "lang, UTF-8, translated title/description, one h1, hreflang alternates", ["AC-05", "NFR-08"], not problems, problems)

    def t05_no_foreign_text(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        unique = {}
        for lang in LANGS:
            others = set()
            for o in LANGS:
                if o != lang:
                    others |= {s for s in strings(CONTENT[o]) if len(s) >= 12}
            unique[lang] = others - set(strings(CONTENT[lang]))
        for lang in LANGS:
            for page in PAGES:
                self.goto(pg, url(self.base, lang, page))
                html = pg.content()
                for s in unique[lang]:
                    escaped = s.replace("&", "&amp;").replace('"', "&quot;")
                    if s in html or escaped in html:
                        problems.append(f"{lang}/{page}: contains text from another language: {s[:50]!r}")
        ctx.close()
        self.record("T05", "No text from another language on any page", ["AC-05", "NFR-08"], not problems, problems)

    def t06_responsive(self):
        problems = []
        for width, height in [(320, 568), (360, 740), (768, 1024), (1366, 768)]:
            ctx = self.context(viewport={"width": width, "height": height}, is_mobile=width < 500, has_touch=width < 500)
            pg = ctx.new_page()
            for lang in LANGS:
                for page in PAGES:
                    self.goto(pg, url(self.base, lang, page))
                    over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if over > 0:
                        problems.append(f"{width}px {lang}/{page}: horizontal overflow {over}px")
                    if width < 500:
                        # Links inside running text are exempt (WCAG 2.5.5 inline exception, NFR-01);
                        # a link that is the only content of its paragraph is a standalone target.
                        small = pg.evaluate("""() => [...document.querySelectorAll('a, button, input, textarea')]
                          .filter(e => e.offsetParent !== null)
                          .filter(e => { const p = e.parentElement.closest('p'); return !p || p.textContent.trim() === e.textContent.trim(); })
                          .map(e => [e.textContent.trim().slice(0,20) || e.className, Math.round(e.getBoundingClientRect().width), Math.round(e.getBoundingClientRect().height)])
                          .filter(([n, w, h]) => w < 44 || h < 44)""")
                        for name, w, h in small:
                            problems.append(f"{width}px {lang}/{page}: small tap target {name!r} {w}x{h}")
            ctx.close()
        self.record("T06", "No horizontal scroll at 320/360/768/1366 px; standalone tap targets >= 44x44 px on phones", ["AC-06", "NFR-01"], not problems, problems)

    def t07_mobile_menu(self):
        ctx = self.context(viewport={"width": 360, "height": 740}, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); problems = []
        self.goto(pg, url(self.base, "ru", "index"))
        if pg.is_visible("#site-nav"): problems.append("menu visible before opening")
        if not pg.is_visible(".menu-button .icon-open") or pg.is_visible(".menu-button .icon-close"): problems.append("closed menu should show the open icon only")
        pg.click(".menu-button")
        if pg.get_attribute(".menu-button", "aria-expanded") != "true": problems.append("aria-expanded not true after open")
        if pg.is_visible(".menu-button .icon-open") or not pg.is_visible(".menu-button .icon-close"): problems.append("open menu should show the close icon only")
        if not pg.is_visible("#site-nav"): problems.append("menu not visible after open")
        pg.keyboard.press("Escape")
        if pg.get_attribute(".menu-button", "aria-expanded") != "false": problems.append("Escape does not close")
        pg.click(".menu-button"); pg.click('#site-nav a[href="plans.html"]'); pg.wait_for_load_state("load")
        if not pg.url.endswith("/ru/plans.html"): problems.append(f"menu link went to {pg.url}")
        ctx.close()
        self.record("T07", "Mobile menu opens, closes with Escape, navigates (2 actions on phones)", ["AC-07", "FR-12", "NFR-02"], not problems, problems)

    def t08_first_screen(self):
        ctx = self.context(viewport={"width": 1366, "height": 768}); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            self.goto(pg, url(self.base, lang, "index"))
            for sel in ["h1", ".role", ".intro"]:
                box = pg.locator(f"main {sel}").bounding_box()
                if not box or box["y"] + box["height"] > 768:
                    problems.append(f"{lang}: {sel} not fully visible on the first screen")
            if pg.text_content("main h1").strip() != CONTENT[lang]["name"]:
                problems.append(f"{lang}: h1 is not the name")
        ctx.close()
        self.record("T08", "Name, programme and introduction visible without scrolling", ["AC-01", "FR-01"], not problems, problems)

    def t09_education(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            self.goto(pg, url(self.base, lang, "education"))
            text = pg.inner_text("main")
            e = CONTENT[lang]["education"]
            for key in ["university", "school_unit", "programme", "year", "highschool"]:
                if e[key] not in text: problems.append(f"{lang}: missing {key}")
            if len(e["subjects"]) != pg.locator(".subject").count(): problems.append(f"{lang}: subject count")
        ctx.close()
        self.record("T09", "Education page shows KBTU, SITE, programme, year, school, subjects", ["AC-08", "FR-04", "FR-05"], not problems, problems)

    def t10_privacy_scan(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            for page in PAGES:
                self.goto(pg, url(self.base, lang, page))
                text = pg.inner_text("body")
                for label, pattern in FORBIDDEN.items():
                    m = pattern.search(text)
                    if m: problems.append(f"{lang}/{page}: {label}: {m.group(0)!r}")
                if pg.locator("img").count(): problems.append(f"{lang}/{page}: contains <img> (no photos planned)")
                if pg.evaluate("document.cookie") != "": problems.append(f"{lang}/{page}: cookies set")
        ctx.close()
        self.record("T10", "No grades, GPA, phone, IDs, photos, placeholders or cookies", ["AC-09", "NFR-04"], not problems, problems)

    def t11_links_assets(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []; internal = set(); external = set(); failed = []
        pg.on("response", lambda r: failed.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        # A request aborted because the test navigated away (Firefox loads the favicon late) is not
        # a broken asset; every asset is requested directly below instead.
        pg.on("requestfailed", lambda r: failed.append(f"failed {r.url} ({r.failure})")
              if "ABORTED" not in (r.failure or "").upper() else None)
        for lang in LANGS:
            for page in PAGES:
                self.goto(pg, url(self.base, lang, page))
                for asset in pg.eval_on_selector_all("link[href], script[src]", "els => els.map(e => e.href || e.src)"):
                    if asset.startswith(self.base): internal.add(asset)
                for href in pg.eval_on_selector_all("a[href]", "els => els.map(a => a.href)"):
                    if href.startswith("mailto:"): continue
                    (internal if href.startswith(self.base) else external).add(href.split("#")[0])
        problems += failed
        for link in sorted(internal):
            r = pg.request.get(link)
            if r.status != 200: problems.append(f"internal {r.status} {link}")
        for link in sorted(external):
            try:
                req = urllib.request.Request(link, headers={"User-Agent": UA})
                status = urllib.request.urlopen(req, timeout=20).status
            except urllib.error.HTTPError as e:
                status = e.code
            except Exception as e:  # network trouble is a failure, too
                status = str(e)
            if status != 200: problems.append(f"external {status} {link}")
        ctx.close()
        self.record("T11", f"All {len(internal)} internal links/assets and {len(external)} external links load", ["AC-10", "FR-06"], not problems, problems)

    def t12_activities(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            self.goto(pg, url(self.base, lang, "activities"))
            text = pg.inner_text("main")
            a = CONTENT[lang]["activities"]
            for item in a["achievements"] + a["extra"] + a["hobbies"]:
                if item["title"] not in text: problems.append(f"{lang}: missing {item['title']!r}")
        ctx.close()
        self.record("T12", "Activities page lists hackathon, competitions, olympiads, team, hobbies", ["AC-11", "FR-07"], not problems, problems)

    def t13_form_validation(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            c = CONTENT[lang]["contact"]
            self.goto(pg, url(self.base, lang, "contact"))
            pg.click(".contact-form button[type=submit]")
            errors = pg.eval_on_selector_all(".field-error", "els => els.map(e => e.textContent)")
            if errors != [c["err_required"]] * 3: problems.append(f"{lang}: empty-submit errors {errors}")
            if pg.evaluate("document.activeElement.id") != "f-name": problems.append(f"{lang}: focus not on first invalid field")
            if pg.get_attribute("#f-email", "aria-invalid") != "true": problems.append(f"{lang}: aria-invalid missing")
            pg.fill("#f-name", "A"); pg.fill("#f-email", "user@"); pg.fill("#f-message", "short")
            pg.click(".contact-form button[type=submit]")
            errors = pg.eval_on_selector_all(".field-error", "els => els.map(e => e.textContent)")
            if errors != [c["err_name"], c["err_email"], c["err_message"]]: problems.append(f"{lang}: invalid-input errors {errors}")
            for bad in ["test,broken@host.dev", "a b@host.dev", "user@host"]:  # R-02
                pg.fill("#f-email", bad)
                pg.click(".contact-form button[type=submit]")
                if pg.text_content("#f-email-error") != c["err_email"]: problems.append(f"{lang}: accepted invalid e-mail {bad!r}")
            pg.fill("#f-name", "<img src=x onerror=alert(1)>")
            pg.click(".contact-form button[type=submit]")
            if pg.locator(".contact-form img").count(): problems.append(f"{lang}: input rendered as HTML")
        ctx.close()
        self.record("T13", "Form rejects empty/invalid input with messages in the page language", ["AC-12", "FR-09", "NFR-05"], not problems, problems)

    def t14_form_mailto(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        requests = []
        captured = []
        if self.browser_name == "chromium":
            cdp = ctx.new_cdp_session(pg)
            cdp.send("Page.enable")
            cdp.on("Page.frameRequestedNavigation", lambda e: captured.append(e["url"]))
        for lang in LANGS:
            c = CONTENT[lang]["contact"]
            if self.browser_name == "firefox":
                # Headless Firefox has no mail handler; after one mailto: attempt the tab stops
                # receiving input, so each language gets a fresh tab (test-harness limitation).
                pg = ctx.new_page()
            self.goto(pg, url(self.base, lang, "contact"))
            pg.on("request", lambda r: requests.append(r.url) if r.method != "GET" else None)
            pg.fill("#f-name", "Test Person"); pg.fill("#f-email", "test@mail.kz")
            pg.fill("#f-message", "Hello! Testing the form & special chars ?=#")
            pg.click(".contact-form button[type=submit]"); pg.wait_for_timeout(500)
            if pg.text_content(".form-status") != c["sent"]: problems.append(f"{lang}: no success note")
            if any(pg.eval_on_selector_all(".field-error", "els => els.map(e => e.textContent)")): problems.append(f"{lang}: errors shown for valid data")
        if requests: problems.append(f"form sent data to a server: {requests}")
        if self.browser_name == "chromium":
            mails = [u for u in captured if u.startswith("mailto:")]
            if len(mails) != 3: problems.append(f"expected 3 mailto navigations, got {len(mails)}")
            for m in mails:
                body = unquote(m)
                if not m.startswith(f"mailto:{OWNER_EMAIL}?subject="): problems.append(f"wrong address: {m[:60]}")
                if "special chars ?=#" not in body or "test@mail.kz" not in body: problems.append("message not encoded/kept intact")
        ctx.close()
        self.record("T14", "Valid form opens a pre-filled e-mail to the owner; nothing is posted", ["AC-13", "FR-09", "NFR-04"], not problems, problems)

    def t15_privacy_link(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            for page in PAGES:
                self.goto(pg, url(self.base, lang, page))
                link = pg.locator(".site-footer a", has_text=CONTENT[lang]["ui"]["footer_privacy"])
                if link.count() != 1: problems.append(f"{lang}/{page}: no footer privacy link"); continue
                if not link.get_attribute("href").endswith(f"{lang}/contact.html#privacy"): problems.append(f"{lang}/{page}: privacy link target")
            self.goto(pg, url(self.base, lang, "contact") + "#privacy")
            if pg.text_content("#privacy h2") != CONTENT[lang]["contact"]["privacy_title"]: problems.append(f"{lang}: privacy heading")
        ctx.close()
        self.record("T15", "Privacy statement linked from every footer, in the page language", ["AC-14", "FR-10"], not problems, problems)

    def t16_keyboard(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            for page in ["index", "contact"]:
                self.goto(pg, url(self.base, lang, page))
                pg.keyboard.press("Tab")
                first = pg.evaluate("[document.activeElement.className, document.activeElement.getAttribute('href')]")
                if first != ["skip-link", "#main"]: problems.append(f"{lang}/{page}: first Tab focuses {first}")
                elif not pg.is_visible(".skip-link") or pg.locator(".skip-link").bounding_box()["y"] < 0:
                    problems.append(f"{lang}/{page}: skip link not visible on focus")
                pg.keyboard.press("Enter")
                if pg.evaluate("document.activeElement.id") != "main": problems.append(f"{lang}/{page}: skip link does not move focus to main")
                seen = 0
                for _ in range(40):
                    pg.keyboard.press("Tab")
                    state = pg.evaluate("""() => { const e = document.activeElement; const s = getComputedStyle(e);
                        return [e.tagName, (e.textContent||'').trim().slice(0,20), s.outlineStyle, s.outlineWidth, e === document.body] }""")
                    if state[4]: break
                    seen += 1
                    if state[2] == "none" or state[3] in ("0px", ""):
                        problems.append(f"{lang}/{page}: no visible focus on {state[0]} {state[1]!r}")
                if seen < 8: problems.append(f"{lang}/{page}: only {seen} focusable elements reached")
        ctx.close()
        self.record("T16", "Skip link first, all controls reachable by Tab with visible focus", ["AC-15", "NFR-03"], not problems, problems)

    def t17_axe(self):
        problems = []
        for viewport in [{"width": 1366, "height": 768}, {"width": 360, "height": 740}]:
            # The site's Content-Security-Policy blocks injected scripts (as it should), so the
            # axe-core injection runs with CSP bypassed in this test context only.
            ctx = self.context(viewport=viewport, bypass_csp=True); pg = ctx.new_page()
            targets = [url(self.base, l, p) for l in LANGS for p in PAGES] + [self.base + "/404.html"]
            for target in targets:
                self.goto(pg, target)
                pg.add_script_tag(content=AXE)
                res = pg.evaluate("async () => (await axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','best-practice']})).violations.map(v => [v.id, v.impact, v.nodes.length, v.nodes[0].target.join(' ')])")
                for vid, impact, n, target_sel in res:
                    tag = "SERIOUS" if impact in ("serious", "critical") else impact
                    problems.append(f"{viewport['width']}px {target.replace(self.base, '')}: {tag} {vid} x{n} ({target_sel})")
            ctx.close()
        serious = [p for p in problems if "SERIOUS" in p]
        self.record("T17", f"axe-core WCAG 2.1 AA: 0 serious/critical (minor findings listed: {len(problems) - len(serious)})", ["AC-16", "NFR-03"], not serious, problems)

    def t18_not_found(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        target = self.base + ("/no-such-page-xyz.html" if self.deployed else "/404.html")
        r = self.goto(pg, target)
        if self.deployed and r.status != 404: problems.append(f"status {r.status}, expected 404")
        hrefs = pg.eval_on_selector_all("a", "els => els.map(a => a.getAttribute('href'))")
        if hrefs != ["/kk/index.html", "/ru/index.html", "/en/index.html"]: problems.append(f"links {hrefs}")
        desc = pg.get_attribute("meta[name=description]", "content") or ""
        if not all(CONTENT[l]["meta"]["notfound"]["description"] in desc for l in LANGS):
            problems.append(f"404 meta description not in all three languages: {desc!r}")
        if pg.evaluate("getComputedStyle(document.body).backgroundColor") == "rgba(0, 0, 0, 0)":
            problems.append("styles not applied on the 404 page")
        if not self.deployed:
            problems_note = "local server has no 404 routing; checked 404.html content only"
        ctx.close()
        self.record("T18", "Unknown URL gives 404 page with links home in KK/RU/EN", ["AC-17", "FR-11"], not problems, problems or ([problems_note] if not self.deployed else []))

    def t19_https(self):
        if not self.deployed:
            return self.skip("T19", "HTTPS redirect and certificate", ["AC-18", "NFR-05"], "local run")
        problems = []
        host = urlparse(self.base).hostname
        ctx = self.context(); pg = ctx.new_page()
        r = self.goto(pg, f"http://{host}/en/index.html")
        if not pg.url.startswith("https://"): problems.append(f"http stayed on {pg.url}")
        chain = []
        req = r.request
        while req.redirected_from:
            req = req.redirected_from; chain.append(req.url)
        if not any(u.startswith("http://") for u in chain): problems.append("no redirect recorded from http://")
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://{host}/", headers={"User-Agent": UA}), timeout=20,
                                   context=ssl.create_default_context())
        except ssl.SSLError as e:
            problems.append(f"certificate problem: {e}")
        headers = r.all_headers()
        for h in ["content-security-policy", "x-content-type-options", "referrer-policy", "x-frame-options"]:
            if h not in headers: problems.append(f"missing header {h}")
        ctx.close()
        self.record("T19", "HTTP redirects to HTTPS, valid certificate, security headers", ["AC-18", "NFR-05"], not problems, problems)

    def t20_weight(self):
        ctx = self.context(); problems = []; sizes = []
        for lang in LANGS:
            for page in PAGES:
                pg = ctx.new_page(); responses = []
                pg.on("response", lambda r: responses.append(r))
                self.goto(pg, url(self.base, lang, page))
                size = 0
                for r in responses:
                    try: size += len(r.body())
                    except Exception: pass
                sizes.append(size); pg.close()
                if size > 100_000: problems.append(f"{lang}/{page}: {size} bytes")
        ctx.close()
        self.record("T20", f"Each page with CSS/JS under 100 KB (largest {max(sizes)} bytes)", ["AC-19", "NFR-06"], not problems, problems)

    def t21_third_party(self):
        ctx = self.context(); pg = ctx.new_page(); hosts = set(); console = []
        host = urlparse(self.base).hostname
        pg.on("request", lambda r: hosts.add(urlparse(r.url).hostname))
        pg.on("console", lambda m: console.append(f"{m.type}: {m.text}") if m.type == "error" else None)
        pg.on("pageerror", lambda e: console.append(f"pageerror: {e}"))
        for lang in LANGS:
            for page in PAGES:
                self.goto(pg, url(self.base, lang, page))
        problems = [f"third-party request to {h}" for h in hosts if h != host] + console
        ctx.close()
        self.record("T21", "No third-party requests and no JavaScript errors", ["NFR-04", "NFR-05"], not problems, problems)

    def t22_no_js(self):
        ctx = self.context(java_script_enabled=False, viewport={"width": 360, "height": 740}); pg = ctx.new_page(); problems = []
        for lang in LANGS:
            self.goto(pg, url(self.base, lang, "projects"))
            if not pg.is_visible("#site-nav"): problems.append(f"{lang}: navigation hidden without JS")
            if pg.is_visible(".menu-button"): problems.append(f"{lang}: useless menu button without JS")
            if pg.locator(".project").count() != len(CONTENT[lang]["projects"]["items"]): problems.append(f"{lang}: projects missing")
        ctx.close()
        self.record("T22", "Site readable and navigable with JavaScript disabled", ["FR-03", "NFR-03"], not problems, problems)

    def t23_reduced_motion(self):
        ctx = self.context(reduced_motion="reduce"); pg = ctx.new_page(); problems = []
        self.goto(pg, url(self.base, "en", "index"))
        anim = pg.evaluate("getComputedStyle(document.querySelector('.content > *')).animationName")
        if anim != "none": problems.append(f"animation {anim} runs with reduced motion")
        ctx.close()
        ctx = self.context(reduced_motion="no-preference"); pg = ctx.new_page()
        self.goto(pg, url(self.base, "en", "index"))
        if pg.evaluate("getComputedStyle(document.querySelector('.content > *')).animationName") == "none":
            problems.append("no entrance animation when motion is allowed")
        ctx.close()
        self.record("T23", "Animations only when the visitor allows motion", ["NFR-03"], not problems, problems)

    def t24_focus_order(self):
        problems = []
        for width, height, open_menu in [(360, 740, True), (768, 1024, True), (1366, 768, False)]:
            ctx = self.context(viewport={"width": width, "height": height}); pg = ctx.new_page()
            for lang in LANGS:
                self.goto(pg, url(self.base, lang, "projects"))
                if open_menu and pg.is_visible(".menu-button"):
                    pg.click(".menu-button")
                pg.evaluate("document.activeElement.blur()")
                pg.keyboard.press("Tab")  # skip link
                seq = []
                for _ in range(20):
                    pg.keyboard.press("Tab")
                    info = pg.evaluate("""() => { const e = document.activeElement;
                        if (!e.closest('.site-header')) return null;
                        const r = e.getBoundingClientRect();
                        return [(e.getAttribute('data-lang') || e.textContent.trim()).slice(0, 12), r.left, r.top] }""")
                    if info is None: break
                    seq.append(info)
                for (n1, x1, y1), (n2, x2, y2) in zip(seq, seq[1:]):
                    same_row = abs(y2 - y1) < 20
                    if (same_row and x2 <= x1) or (not same_row and y2 < y1):
                        problems.append(f"{width}px {lang}: focus moves from {n1!r} ({x1:.0f},{y1:.0f}) back to {n2!r} ({x2:.0f},{y2:.0f})")
            ctx.close()
        self.record("T24", "Keyboard focus order in the header follows the visual order (360/768/1366 px)", ["AC-15", "NFR-03"], not problems, problems)

    def t25_focus_visible_with_menu(self):
        problems = []
        for width, height in [(320, 568), (320, 256), (360, 740)]:
            ctx = self.context(viewport={"width": width, "height": height}); pg = ctx.new_page()
            for lang in LANGS:
                self.goto(pg, url(self.base, lang, "projects"))
                pg.click(".menu-button")
                for _ in range(len(PAGES) + 3):  # all menu links and a few elements after the menu
                    pg.keyboard.press("Tab")
                    state = pg.evaluate("""() => { const e = document.activeElement; const r = e.getBoundingClientRect();
                        const x = Math.min(Math.max(r.left + r.width / 2, 0), innerWidth - 1), y = r.top + Math.min(r.height / 2, 10);
                        const hit = (y >= 0 && y < innerHeight) ? document.elementFromPoint(x, y) : null;
                        return [(e.textContent || '').trim().slice(0, 20), Math.round(r.top), !!hit && (hit === e || e.contains(hit))] }""")
                    if not state[2]:
                        problems.append(f"{width}x{height} {lang}: focused {state[0]!r} at y={state[1]} is hidden")
            ctx.close()
        self.record("T25", "Focused element stays visible while the mobile menu is open (320x568, 320x256, 360x740)", ["AC-15", "NFR-03"], not problems, problems)

    def t26_form_without_js(self):
        ctx = self.context(java_script_enabled=False); pg = ctx.new_page(); problems = []
        captured = []
        if self.browser_name == "chromium":
            cdp = ctx.new_cdp_session(pg); cdp.send("Page.enable")
            cdp.on("Page.frameRequestedNavigation", lambda e: captured.append(e["url"]))
        for lang in LANGS:
            self.goto(pg, url(self.base, lang, "contact"))
            if pg.get_attribute(".contact-form", "novalidate") is not None:
                problems.append(f"{lang}: form has novalidate, browser checks are off without JavaScript")
            pg.click(".contact-form button[type=submit]"); pg.wait_for_timeout(300)
            pg.fill("#f-name", "Test"); pg.fill("#f-email", "not-an-address"); pg.fill("#f-message", "Hello there, testing")
            pg.click(".contact-form button[type=submit]"); pg.wait_for_timeout(300)
        if captured:
            problems.append(f"empty or invalid form still opened {len(captured)} e-mail draft(s): {captured[0][:50]}")
        ctx.close()
        self.record("T26", "Without JavaScript the browser's own validation blocks empty or invalid form data", ["AC-12", "FR-09"], not problems, problems)

    def t27_field_contrast(self):
        ctx = self.context(); pg = ctx.new_page(); problems = []
        self.goto(pg, url(self.base, "en", "contact"))
        ratios = pg.evaluate("""() => {
            const rgb = c => c.match(/\\d+(\\.\\d+)?/g).slice(0, 3).map(Number);
            const lum = c => { const v = rgb(c).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; });
                               return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
            const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
            const page = getComputedStyle(document.body).backgroundColor;
            return [...document.querySelectorAll('.field input, .field textarea')].map(f => {
                const s = getComputedStyle(f);
                return [f.id, ratio(s.borderTopColor, page), ratio(s.borderTopColor, s.backgroundColor)]; }); }""")
        for fid, vs_page, vs_fill in ratios:
            if vs_page < 3 or vs_fill < 3:
                problems.append(f"#{fid}: border contrast {vs_page:.2f}:1 vs page, {vs_fill:.2f}:1 vs field (need 3:1)")
        ctx.close()
        self.record("T27", "Form field borders reach 3:1 contrast (WCAG 1.4.11)", ["AC-16", "NFR-03"], not problems, problems)

    def run(self, only=None):
        for name in sorted(n for n in dir(self) if re.match(r"t\d\d_", n)):
            if only and name[:3].upper() not in only:
                continue
            try:
                getattr(self, name)()
            except Exception as e:  # a crashing check is a failing check
                tid = name[:3].upper()
                self.record(tid, name, [], False, [f"check crashed: {type(e).__name__}: {e}"])
        self.browser.close()
        return self.results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", nargs="?", default="http://localhost:8000")
    ap.add_argument("--browser", default="chromium", choices=["chromium", "firefox"])
    ap.add_argument("--only", nargs="*", help="run only these checks, e.g. --only T17 T19")
    args = ap.parse_args()
    with sync_playwright() as pw:
        runner = Runner(args.base, args.browser, pw)
        results = runner.run(set(args.only or []))
    target = "deployed" if runner.deployed else "local"
    suffix = "-only-" + "-".join(sorted(args.only)) if args.only else ""
    out = ROOT / "tests" / "results" / f"{target}-{args.browser}{suffix}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"base": args.base, "browser": args.browser, "date": time.strftime("%Y-%m-%d %H:%M %Z"),
                               "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    counts = {s: sum(r["status"] == s for r in results) for s in ("PASS", "FAIL", "SKIP")}
    print(f"\n{target} / {args.browser}: {counts} -> {out.relative_to(ROOT)}")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
