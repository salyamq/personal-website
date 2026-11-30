"""Make editable .docx copies of the report and the AI evidence (for Word or Google Docs).

Usage:
  uv run --with-requirements requirements-dev.txt --with pypandoc_binary python tools/make_editable.py \
      REPORT.html EVIDENCE.html OUT_DIR

The HTML inputs come from tools/make_report.py and tools/make_ai_evidence.py with an .html output
path. SVG figures are rendered to PNG first (Word and Google Docs do not show Mermaid SVG text).
"""
import base64
import os
import re
import sys
import tempfile
from pathlib import Path

import pypandoc
from playwright.sync_api import sync_playwright

SVG_URI = re.compile(r'data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)')


def svgs_to_png(page_html: str) -> str:
    chrome = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = p.chromium.launch(**({"executable_path": chrome, "args": ["--no-sandbox"]} if Path(chrome).exists() else {}))
        pg = b.new_page(device_scale_factor=2, viewport={"width": 1400, "height": 1000})

        def render(match):
            svg = Path(tmp) / "fig.svg"
            svg.write_bytes(base64.b64decode(match.group(1)))
            pg.goto(svg.as_uri())
            png = pg.locator("svg").first.screenshot()
            return "data:image/png;base64," + base64.b64encode(png).decode()

        out = SVG_URI.sub(render, page_html)
        b.close()
    return out


def main():
    report, evidence, out_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)
    for src, name in [(report, "01_Report.docx"), (evidence, "03_AI_Evidence.docx")]:
        html = svgs_to_png(src.read_text(encoding="utf-8"))
        html = re.sub(r"<style>.*?</style>", "", html, flags=re.S)  # Word gets its own default styles
        pypandoc.convert_text(html, "docx", format="html", outputfile=str(out_dir / name))
        print("wrote", out_dir / name)


if __name__ == "__main__":
    main()
