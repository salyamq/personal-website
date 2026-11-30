# Salim Tokhtobayev: personal website (KBTU Software Engineering, TSIS #01)

A static personal website in Kazakh, Russian and English, built through a documented
vibe-coding workflow (AI assistant: Lor, model Claude) and hosted on an InfinityFree free subdomain.

- Live site: https://24b070520.infinityfreeapp.com
- Requirements: [docs/01-requirements.md](docs/01-requirements.md)
- Content, privacy and ethics: [docs/02-content-privacy.md](docs/02-content-privacy.md)
- Design, UML and decisions: [docs/03-design.md](docs/03-design.md)
- Testing and traceability: [docs/04-testing.md](docs/04-testing.md)
- Instructions for AI agents: [AGENTS.md](AGENTS.md)

## Build and preview

Requirements: Python 3.10+ and [uv](https://docs.astral.sh/uv/) (or `pip install jinja2`).

```sh
uv run --with jinja2 python build.py      # writes dist/
python3 -m http.server -d dist 8000       # open http://localhost:8000
```

## Test

```sh
python3 -m http.server -d dist 8000 &
uv run --with playwright python tests/run_checks.py http://localhost:8000 --browser chromium
uv run --with playwright python tests/run_checks.py https://24b070520.infinityfreeapp.com --browser firefox
```

23 checks mapped to the acceptance criteria; results go to `tests/results/`. See
[docs/04-testing.md](docs/04-testing.md) for the traceability table and defects.

## Deploy

Upload the **contents** of `dist/` (including the hidden `.htaccess`) into `htdocs/` of the
InfinityFree account through the File Manager or FTP. No passwords or FTP details are stored in
this repository.

## Structure

See the repository map in [AGENTS.md](AGENTS.md).

## Licence

Code (templates, styles, scripts, build and test tooling) is under the MIT licence, see
[LICENSE](LICENSE). Text content in `content/` is © Salim Tokhtobayev, all rights reserved.
