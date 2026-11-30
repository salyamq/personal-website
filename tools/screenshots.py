"""Take launch-evidence screenshots of the deployed site (desktop 1366 px and phone 390 px).

Usage: uv run --with-requirements requirements-dev.txt python tools/screenshots.py [BASE_URL]
"""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://24b070520.infinityfreeapp.com").rstrip("/")
OUT = Path(__file__).resolve().parent.parent / "evidence" / "screenshots" / "final"
OUT.mkdir(parents=True, exist_ok=True)
PAGES = ["index", "education", "projects", "activities", "plans", "contact"]

with sync_playwright() as p:
    chrome = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")
    b = p.chromium.launch(**({"executable_path": chrome, "args": ["--no-sandbox"]} if Path(chrome).exists() else {}))
    for tag, kw in [("desktop", dict(viewport={"width": 1366, "height": 860})),
                    ("mobile", dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True))]:
        ctx = b.new_context(reduced_motion="reduce", **kw); pg = ctx.new_page()
        for lang in ["kk", "ru", "en"]:
            for page in PAGES:
                pg.goto(f"{BASE}/{lang}/{page}.html", wait_until="networkidle")
                pg.screenshot(path=OUT / f"{tag}-{lang}-{page}.png", full_page=True)
        pg.goto(f"{BASE}/no-such-page.html", wait_until="networkidle")
        pg.screenshot(path=OUT / f"{tag}-404.png")
        if tag == "mobile":
            pg.goto(f"{BASE}/kk/index.html", wait_until="networkidle"); pg.click(".menu-button")
            pg.screenshot(path=OUT / "mobile-kk-menu-open.png")
            pg.goto(f"{BASE}/ru/contact.html", wait_until="networkidle")
            pg.click(".contact-form button[type=submit]")
            pg.screenshot(path=OUT / "mobile-ru-contact-validation.png")
        ctx.close()
    b.close()
print("saved to", OUT)
