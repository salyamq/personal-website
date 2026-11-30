"""Build the static site into dist/.

Usage:  uv run --with-requirements requirements-dev.txt python build.py

Steps: load content/{kk,ru,en}.json -> check that every language has the same keys and
no forbidden content -> render templates/ with Jinja2 -> copy assets/ -> write dist/.
The build stops with a list of problems instead of producing a broken site.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "assets"
DIST = ROOT / "dist"

LANGS = ["kk", "ru", "en"]          # order shown in the language selector
DEFAULT_LANG = "en"
PAGES = ["index", "education", "projects", "activities", "plans", "contact"]
EMAIL = "salim09291610@gmail.com"
# Public address; hreflang alternates must be absolute URLs (D-02).
SITE_URL = "https://24b070520.infinityfreeapp.com"
PROFILES = [
    {"label": "GitHub", "url": "https://github.com/salyamq"},
    {"label": "Hugging Face", "url": "https://huggingface.co/salyamq"},
]

# Content that must never be published (NFR-04) or left over from generation (T4 clean-up).
FORBIDDEN = {
    "phone number": re.compile(r"(\+7|8)[\s(-]*7\d{2}[\s)-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}"),
    "GPA": re.compile(r"\bGPA\b", re.I),
    "numeric grade": re.compile(r"\b\d{2}[.,]\d{1,2}\s*(/\s*100|%)"),
    "placeholder": re.compile(r"lorem ipsum|\bTODO\b|\bTBD\b|\bFIXME\b|example\.com|\[insert", re.I),
}


def load_content() -> dict[str, dict]:
    return {lang: json.loads((CONTENT / f"{lang}.json").read_text(encoding="utf-8")) for lang in LANGS}


def shape(value, path: str = "") -> set[str]:
    """Return every key path in a JSON value; list lengths are part of the shape."""
    paths = {path}
    if isinstance(value, dict):
        for key, child in value.items():
            paths |= shape(child, f"{path}.{key}" if path else key)
    elif isinstance(value, list):
        paths.add(f"{path}[len={len(value)}]")
        for i, child in enumerate(value):
            paths |= shape(child, f"{path}[{i}]")
    return paths


def strings(value, path: str = ""):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from strings(child, f"{path}.{key}" if path else key)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from strings(child, f"{path}[{i}]")
    elif isinstance(value, str):
        yield path, value


def check(content: dict[str, dict]) -> list[str]:
    problems = []
    reference = shape(content[DEFAULT_LANG])
    for lang in LANGS:
        current = shape(content[lang])
        for missing in sorted(reference - current):
            problems.append(f"{lang}: missing {missing}")
        for extra in sorted(current - reference):
            problems.append(f"{lang}: extra {extra}")
        for path, text in strings(content[lang]):
            if not text.strip():
                problems.append(f"{lang}: empty text at {path}")
            for label, pattern in FORBIDDEN.items():
                if pattern.search(text):
                    problems.append(f"{lang}: {label} at {path}: {text[:60]!r}")
    for page in PAGES + ["notfound"]:
        if page not in content[DEFAULT_LANG]["meta"]:
            problems.append(f"meta for page {page!r} is missing")
    return problems


def page_file(page: str) -> str:
    return f"{page}.html"


def render_site(content: dict[str, dict]) -> int:
    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(["html"]),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    common = {
        "langs": [(code, content[code]["lang_name"]) for code in LANGS],
        "pages": PAGES,
        "page_file": page_file,
        "email": EMAIL,
        "site_url": SITE_URL,
        "profiles": PROFILES,
        "all": content,
    }
    if DIST.exists():
        shutil.rmtree(DIST)
    count = 0
    for lang in LANGS:
        (DIST / lang).mkdir(parents=True)
        for page in PAGES:
            html = env.get_template(f"{page}.html").render(
                **common, lang=lang, t=content[lang], page=page, root="../"
            )
            (DIST / lang / page_file(page)).write_text(html, encoding="utf-8")
            count += 1
    # Root language chooser and the shared 404 page live at the site root.
    (DIST / "index.html").write_text(
        env.get_template("root.html").render(**common, lang=DEFAULT_LANG, t=content[DEFAULT_LANG], root=""),
        encoding="utf-8",
    )
    (DIST / "404.html").write_text(
        env.get_template("404.html").render(**common, lang=DEFAULT_LANG, t=content[DEFAULT_LANG], root="/"),
        encoding="utf-8",
    )
    shutil.copytree(ASSETS, DIST / "assets", ignore=shutil.ignore_patterns(".htaccess"))
    shutil.copy(ASSETS / ".htaccess", DIST / ".htaccess")
    return count + 2


def main() -> int:
    content = load_content()
    problems = check(content)
    if problems:
        print("Build stopped, fix the content first:", *problems, sep="\n  ")
        return 1
    pages = render_site(content)
    print(f"Built {pages} pages into {DIST.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
