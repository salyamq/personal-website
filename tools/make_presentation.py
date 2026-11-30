"""Build 05_presentation.pptx (16:9, dark theme matching the site).

Usage: uv run --with-requirements requirements-dev.txt python tools/make_presentation.py OUT.pptx FINAL_COMMIT
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "evidence" / "screenshots" / "final"
BG, SURFACE, LINE = RGBColor(0x0E, 0x0F, 0x11), RGBColor(0x16, 0x18, 0x1B), RGBColor(0x2A, 0x2E, 0x33)
TEXT, MUTED, ACCENT = RGBColor(0xE9, 0xE7, 0xE3), RGBColor(0xA3, 0xA7, 0xAE), RGBColor(0xE3, 0xB2, 0x60)
FONT = "Calibri"


def crop_png(src: Path, height_px: int, dst: Path) -> Path:
    """Keep the top part of a tall full-page screenshot."""
    from PIL import Image
    im = Image.open(src)
    im.crop((0, 0, im.width, min(height_px, im.height))).save(dst)
    return dst


def svg_to_png(svg: Path, dst: Path, w: int, h: int) -> Path:
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", f"--screenshot={dst}",
                    f"--window-size={w},{h}", svg.as_uri()], check=True, capture_output=True)
    return dst


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(13.333), Inches(7.5)
        self.n = 0

    def slide(self, title=None, kicker=None):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
        self.n += 1
        if kicker:
            self.text(s, kicker, 0.7, 0.45, 11, 0.4, 13, ACCENT, mono=True)
        if title:
            self.text(s, title, 0.7, 0.8, 12, 0.9, 30, TEXT, bold=True)
        self.text(s, f"{self.n:02d}", 12.3, 6.95, 0.6, 0.3, 10, MUTED, mono=True)
        return s

    def text(self, s, content, x, y, w, h, size=16, color=TEXT, bold=False, mono=False):
        box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = box.text_frame; tf.word_wrap = True
        lines = content if isinstance(content, list) else [content]
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            run = p.add_run(); run.text = line
            run.font.size = Pt(size); run.font.bold = bold; run.font.color.rgb = color
            run.font.name = "Consolas" if mono else FONT
            p.space_after = Pt(6)
        return box

    def bullets(self, s, items, x=0.7, y=1.9, w=6.2, h=4.8, size=17):
        box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = box.text_frame; tf.word_wrap = True
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            head, _, tail = item.partition(" — ")
            r1 = p.add_run(); r1.text = "▸ " + head
            r1.font.size = Pt(size); r1.font.color.rgb = TEXT; r1.font.bold = bool(tail); r1.font.name = FONT
            if tail:
                r2 = p.add_run(); r2.text = " — " + tail
                r2.font.size = Pt(size); r2.font.color.rgb = MUTED; r2.font.name = FONT
            p.space_after = Pt(10)

    def card(self, s, x, y, w, h, title, body, size=14):
        shp = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
        shp.fill.solid(); shp.fill.fore_color.rgb = SURFACE; shp.line.color.rgb = LINE
        self.text(s, title, x + 0.2, y + 0.12, w - 0.4, 0.5, 13, ACCENT, mono=True)
        self.text(s, body, x + 0.2, y + 0.55, w - 0.4, h - 0.6, size, TEXT)

    def image(self, s, path, x, y, w=None, h=None):
        kw = {}
        if w: kw["width"] = Inches(w)
        if h: kw["height"] = Inches(h)
        pic = s.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)
        pic.line.color.rgb = LINE
        return pic


def main():
    out, commit = Path(sys.argv[1]), sys.argv[2]
    tmp = Path(tempfile.mkdtemp())
    d = Deck()

    s = d.slide(kicker="KBTU · SOFTWARE ENGINEERING · TSIS #01")
    d.text(s, "Vibe-Coded Personal Website", 0.7, 2.2, 12, 1.2, 44, TEXT, bold=True)
    d.text(s, "Salim Tokhtobayev · Information Systems, 3rd year", 0.7, 3.4, 12, 0.6, 22, MUTED)
    d.text(s, ["https://24b070520.infinityfreeapp.com", f"github.com/salyamq/personal-website · tag v1.0 · {commit}"], 0.7, 4.4, 12, 1.0, 16, ACCENT, mono=True)
    d.text(s, "Built with Lor (AI agent, claude-opus-5-5) · reviewed by an independent agent (gpt-6.2-sol) · 2026-11-30", 0.7, 6.3, 12, 0.5, 13, MUTED)

    s = d.slide("The task and the constraints", "01 · GOAL")
    d.bullets(s, ["Personal website — education at KBTU, school, subjects, projects, achievements, plans, contact",
                  "Kazakh, Russian, English — complete content, page metadata and messages in every language",
                  "Desktop and phone — 320 px to 1920 px, keyboard and screen-reader friendly",
                  "Free hosting — InfinityFree free plan and subdomain, no host or domain bought",
                  "No private data — no grades, phone, address, photos or documents",
                  "Traceable process — requirements → design → code → tests → review → launch"], w=11.8)

    s = d.slide("Development history", "02 · HOW IT WAS BUILT")
    steps = [("E0–E1", "Brief, requirements,\nprivacy, design, UML"), ("E2", "Exact first prompt →\n20 pages, 3 languages"),
             ("E3", "First deploy to\nInfinityFree (HTTPS)"), ("E4", "23 checks × 4 runs,\nLighthouse → 4 defects"),
             ("E5", "4 fixes, each with a\ntest and a commit"), ("E6", "Independent agent\nreview: 12 findings"),
             ("E7", "9 accepted, 2 corrected,\n1 rejected; refactor"), ("Launch", "27/27 checks on the\npublic URL, 2 browsers")]
    for i, (k, v) in enumerate(steps):
        x = 0.7 + (i % 4) * 3.05; y = 2.0 + (i // 4) * 2.3
        d.card(s, x, y, 2.85, 2.0, k, v, 15)
    d.text(s, "All on 2026-11-30 · two iterations · 5 checkpoints logged as self-reviews", 0.7, 6.6, 12, 0.4, 13, MUTED)

    s = d.slide("What the site looks like", "03 · RESULT")
    d.image(s, crop_png(SHOTS / "desktop-kk-index.png", 860, tmp / "d.png"), 0.7, 1.8, w=7.6)
    d.image(s, crop_png(SHOTS / "mobile-ru-projects.png", 1688, tmp / "m1.png"), 8.6, 1.8, h=4.9)
    d.image(s, SHOTS / "mobile-kk-menu-open.png", 10.95, 1.8, h=4.9)
    d.text(s, "Kazakh home on desktop · Russian projects and the open menu on a phone", 0.7, 6.65, 8, 0.4, 13, MUTED)

    s = d.slide("Key features", "04 · FEATURES")
    d.bullets(s, ["6 pages × 3 languages — Home, Education, Projects, Activities, Plans, Contact",
                  "Language switch keeps your page — and the root opens your saved or browser language",
                  "Contact form — validates in the page language, opens your mail app, stores nothing",
                  "Works without JavaScript — navigation, content and form validation still work",
                  "Accessible — skip link, visible focus, 44 px targets, 3:1 field borders, reduced motion",
                  "Fast and private — 26 KB per page, no cookies, trackers, fonts or CDNs"], w=7.2)
    d.image(s, SHOTS / "mobile-ru-contact-validation.png", 8.4, 1.6, h=5.2)

    s = d.slide("Architecture and design decisions", "05 · DESIGN")
    d.card(s, 0.7, 1.8, 5.9, 2.2, "PIPELINE", "content/{kk,ru,en}.json + Jinja2 templates + assets\n→ build.py (checks keys, types, privacy; staged build)\n→ dist/ → File Manager → InfinityFree htdocs/", 14)
    d.card(s, 0.7, 4.2, 5.9, 2.3, "WHY", "DD-1 one static page per language: correct lang/title, no JS needed\nDD-2 mailto form: free host has no mail(), no data stored\nDD-3 system fonts, own CSS: no third-party requests\nDD-4 multi-page: a real URL and title per page", 13)
    d.image(s, svg_to_png(ROOT / "docs" / "diagrams" / "sitemap.svg", tmp / "sitemap.png", 1000, 800), 7.0, 1.8, h=4.8)

    s = d.slide("Quality evidence", "06 · TESTING")
    for i, (k, v) in enumerate([("27 checks", "automated in Chrome and Firefox,\nlocal and on the public URL"),
                                ("19 / 19", "acceptance criteria traced\nto tests and results"),
                                ("100 · 100 · 100 · 100", "Lighthouse: performance,\naccessibility, practices, SEO"),
                                ("0", "axe-core accessibility violations\non 19 pages, 2 widths"),
                                ("7 unit tests", "for the build script\n(types, staged build)"),
                                ("1 person", "manual test on a phone:\nno defects found")]):
        d.card(s, 0.7 + (i % 3) * 4.05, 1.9 + (i // 3) * 2.35, 3.8, 2.1, k, v, 15)

    s = d.slide("Challenges and how they were solved", "07 · CHALLENGES")
    d.bullets(s, ["Looked fine, was not — round 1 found a 32 px tap target, ignored hreflang, wrong focus order, a menu icon that never changed",
                  "Free host quirks — empty replies to non-browser clients and occasional 30 s stalls: tests run in real browsers with retries",
                  "Test harness vs. site — headless Firefox froze after mailto, our own CSP blocked the axe test: fixed the tests, not the site",
                  "Not every AI suggestion is right — R-09 fix measured: layout shift 0 → 0.13–0.19 on phones, so it was rejected",
                  "Privacy vs. content — transcript used only to pick subjects; no grades anywhere, checked by build and tests"], w=11.9, size=16)

    s = d.slide("AI workflow", "08 · VIBE CODING, DONE CAREFULLY")
    d.bullets(s, ["7 documented exchanges — requirements and design, implementation, deployment, testing, debugging, review, refactoring",
                  "Context engineering — every prompt named requirement IDs, AGENTS.md, docs and constraints",
                  "Independent review — a separate session with another model; all 12 findings reproduced before deciding",
                  "Decisions stayed mine — 9 accepted, 2 corrected, 1 rejected with measured evidence",
                  "Verified, not trusted — each fix has a test that fails on the old code; refactor output byte-identical"], w=11.9)

    s = d.slide("Summary", "09 · REPORT IN ONE SLIDE")
    d.bullets(s, ["Live — https://24b070520.infinityfreeapp.com over HTTPS, three complete languages",
                  "Traceable — 12 FR, 8 NFR, 9 user stories, 19 acceptance criteria → 27 checks",
                  "Secure and private — CSP and security headers, no cookies or trackers, nothing stored",
                  "Limitations — free-host quirks, mail-app-based form, Safari/iOS not tested",
                  "Next — serverless contact endpoint with spam protection, Safari tests, project write-ups"], w=11.9)
    d.text(s, "Thank you · Рақмет · Спасибо", 0.7, 6.3, 12, 0.6, 22, ACCENT, bold=True)

    d.prs.save(out)
    print("wrote", out, f"({d.n} slides)")


if __name__ == "__main__":
    main()
