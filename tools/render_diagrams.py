"""Render docs/diagrams/*.mmd to SVG with Mermaid in a headless browser (documentation only).

Usage: uv run --with-requirements requirements-dev.txt python tools/render_diagrams.py
Needs network access to load Mermaid from jsDelivr; the website itself never loads it.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGE = """<!doctype html><html><body><div id=out></div>
<script type=module>
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
mermaid.initialize({startOnLoad:false, theme:'neutral', securityLevel:'strict'});
window.render = async (src) => (await mermaid.render('d' + Math.random().toString(36).slice(2), src)).svg;
window.ready = true;
</script></body></html>"""

with sync_playwright() as p:
    import os
    chrome = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")
    b = p.chromium.launch(**({"executable_path": chrome, "args": ["--no-sandbox"]} if Path(chrome).exists() else {}))
    pg = b.new_page()
    pg.set_content(PAGE)
    pg.wait_for_function("window.ready === true", timeout=60000)
    for src in sorted((ROOT / "docs" / "diagrams").glob("*.mmd")):
        svg = pg.evaluate("s => window.render(s)", src.read_text(encoding="utf-8"))
        svg = svg.replace("<br>", "<br/>")  # Mermaid emits HTML line breaks; SVG files must be valid XML
        src.with_suffix(".svg").write_text(svg, encoding="utf-8")
        print("rendered", src.with_suffix(".svg").relative_to(ROOT))
    b.close()
