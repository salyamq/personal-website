"""Build 01_Report.pdf from docs/*.md, the rendered diagrams, wireframes and launch screenshots.

Usage: uv run --with-requirements requirements-dev.txt python tools/make_report.py OUT.pdf [FINAL_COMMIT]
"""
import base64
import html
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DOCS = ["01-requirements.md", "02-content-privacy.md", "03-design.md", "04-testing.md", "05-launch.md"]


def data_uri(path: Path) -> str:
    mime = "image/svg+xml" if path.suffix == ".svg" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def figure(path: Path, caption: str, cls: str = "") -> str:
    return (f'<figure class="{cls}"><img src="{data_uri(path)}" alt="{html.escape(caption)}">'
            f"<figcaption>{html.escape(caption)}</figcaption></figure>")


def main():
    out = Path(sys.argv[1])
    commit = sys.argv[2] if len(sys.argv) > 2 else subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"])
    body = []
    for name in DOCS:
        text = (ROOT / "docs" / name).read_text(encoding="utf-8")
        body.append(f'<section class="doc">{md.reset().convert(text)}</section>')
        if name == "03-design.md":
            d = ROOT / "docs" / "diagrams"; w = ROOT / "docs" / "wireframes"
            body.append('<section class="figs"><h2>3.8 Figures: sitemap, UML, wireframes</h2>'
                        + figure(d / "sitemap.svg", "Figure 1. Sitemap (docs/diagrams/sitemap.mmd)")
                        + figure(d / "sequence-language-and-contact.svg", "Figure 2. Sequence diagram: language detection, switching and contact form (docs/diagrams/sequence-language-and-contact.mmd)")
                        + figure(d / "class-components.svg", "Figure 3. Class / component diagram of the build and the site (docs/diagrams/class-components.mmd)")
                        + '<div class="grid2">'
                        + figure(w / "home-desktop.svg", "Figure 4. Wireframe: Home, desktop")
                        + figure(w / "inner-desktop.svg", "Figure 5. Wireframe: inner page, desktop")
                        + figure(w / "contact-desktop.svg", "Figure 6. Wireframe: Contact, desktop")
                        + '</div><div class="grid3">'
                        + figure(w / "home-mobile.svg", "Figure 7. Wireframe: Home, phone")
                        + figure(w / "menu-mobile.svg", "Figure 8. Wireframe: open menu, phone")
                        + "</div></section>")
        if name == "05-launch.md":
            s = ROOT / "evidence" / "screenshots" / "final"
            shots = [("desktop-kk-index.png", "Home, Kazakh, desktop"), ("desktop-ru-projects.png", "Projects, Russian, desktop"),
                     ("desktop-en-education.png", "Education, English, desktop"), ("desktop-en-contact.png", "Contact, English, desktop")]
            phone = [("mobile-kk-index.png", "Home, Kazakh, phone"), ("mobile-kk-menu-open.png", "Open menu, phone"),
                     ("mobile-ru-contact-validation.png", "Form validation, Russian, phone"), ("mobile-en-activities.png", "Activities, English, phone"),
                     ("mobile-404.png", "404 page, phone"), ("mobile-ru-plans.png", "Plans, Russian, phone")]
            body.append('<section class="figs"><h2>5.4 Launch screenshots (public URL, 2026-11-30)</h2><div class="grid2">'
                        + "".join(figure(s / f, f"Deployed: {c}", "shot") for f, c in shots)
                        + '</div><div class="grid3">'
                        + "".join(figure(s / f, f"Deployed: {c}", "shot phone") for f, c in phone)
                        + "</div></section>")
    ai = markdown.markdown((ROOT / "evidence" / "ai-log.md").read_text(encoding="utf-8"), extensions=["tables"])
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>01 Report</title><style>
@page {{ size: A4; margin: 16mm 15mm 18mm; }}
body {{ font: 10.5pt/1.5 "Noto Sans", "DejaVu Sans", Arial, sans-serif; color: #111; }}
h1 {{ font-size: 18pt; margin: 0 0 8pt; break-after: avoid; }} h2 {{ font-size: 13pt; margin: 16pt 0 6pt; break-after: avoid; }}
h3 {{ font-size: 11pt; break-after: avoid; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.3pt; margin: 6pt 0 10pt; }}
th, td {{ border: 1px solid #aaa; padding: 3pt 4pt; vertical-align: top; text-align: left; }} th {{ background: #eee; }}
tr {{ break-inside: avoid; }}
code {{ font: 8.8pt "DejaVu Sans Mono", monospace; background: #f2f2f2; padding: 0 2px; }}
pre {{ background: #f6f6f6; padding: 6pt; font-size: 8.5pt; white-space: pre-wrap; }}
blockquote {{ margin: 6pt 0; padding: 4pt 10pt; border-left: 3px solid #b07a1c; background: #faf6ee; }}
section.doc, section.figs {{ break-before: page; }}
figure {{ margin: 8pt 0; break-inside: avoid; text-align: center; }} figure img {{ max-width: 100%; max-height: 210mm; border: 1px solid #ddd; }}
figcaption {{ font-size: 8.5pt; color: #444; margin-top: 3pt; }}
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; }} .grid3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8pt; }}
figure.shot img {{ max-height: 95mm; object-fit: cover; object-position: top; }} figure.phone img {{ max-height: 120mm; }}
.cover {{ height: 250mm; display: flex; flex-direction: column; justify-content: center; }}
.cover h1 {{ font-size: 26pt; }} .cover p {{ font-size: 11.5pt; margin: 3pt 0; }}
</style></head><body>
<section class="cover">
<p>Kazakh-British Technical University · School of Information Technology and Engineering</p>
<p>Software Engineering · Teacher-Supervised Individual Study #01</p>
<h1>Vibe-Coded Personal Website<br>01 · Report</h1>
<p><b>Student:</b> Salim Tokhtobayev, Information Systems, 3rd year</p>
<p><b>Public URL:</b> https://24b070520.infinityfreeapp.com</p>
<p><b>Repository:</b> https://github.com/salyamq/personal-website (release tag <code>v1.0</code>, commit <code>{html.escape(commit)}</code>)</p>
<p><b>AI tools:</b> Lor (Mirendil) agent, model claude-opus-5-5; independent reviewer: separate Lor session, model gpt-6.2-sol</p>
<p><b>Languages of the site:</b> Kazakh, Russian, English</p>
<p><b>Date:</b> 2026-11-30</p>
<p style="margin-top:14pt">Contents: 1 Requirements and Agile plan · 2 Content, privacy and ethics · 3 Design and UML ·
4 Testing, traceability, review · 5 Launch evidence and reflection · 6 AI-use record. Exact prompts and responses: 03_AI_Evidence.pdf.</p>
</section>
{''.join(body)}
<section class="doc"><h1>6. AI workflow and AI-use record</h1>
<p>Context engineering: every implementation prompt pointed the agent to the requirement IDs, <code>AGENTS.md</code>
(scope, repository map, commands, conventions, acceptance rule) and the relevant documents instead of a vague
request. The agent worked in the repository, ran the build and the tests itself, and every phase ended with a commit.
Full prompts and responses for exchanges E1–E7 are in <b>03_AI_Evidence.pdf</b>; E0 (reading the brief) is summarised in the table below.</p>{ai}</section>
</body></html>"""
    if out.suffix == ".html":  # editable source for Word / Google Docs conversion
        out.write_text(page, encoding="utf-8")
        print("wrote", out)
        return
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "report.html"
        src.write_text(page, encoding="utf-8")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", src.as_uri()], check=True, capture_output=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
