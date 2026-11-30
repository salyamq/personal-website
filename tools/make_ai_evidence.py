"""Build 03_AI_Evidence.pdf from exported Lor session logs.

Usage:
  lor session inspect --session-id <main>     > /tmp/main-session.jsonl
  lor session inspect --session-id <reviewer> > /tmp/review-session.jsonl
  uv run --with-requirements requirements-dev.txt python tools/make_ai_evidence.py /tmp/main-session.jsonl /tmp/review-session.jsonl OUT.pdf

Only the owner's prompts and the assistant's text replies are reproduced, verbatim. System
instructions, memory notes, tool definitions and tool output are not included (they are not part of
the exchange and may contain unrelated private data). Attached images are listed, not reproduced:
the transcript screenshots contain grades, which must not be published.
"""
import html
import json

import markdown
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Exchanges: (id, phase, start timestamp of the first owner prompt, owner's evaluation)
EXCHANGES = [
    ("E0", "Planning: understanding the brief and splitting the work", "2026-11-30T11:43:50",
     "Useful: the assistant read all 54 slides and separated what it may do from what I must do myself "
     "(real facts, accounts, translation review, a human tester, decisions, the demo). I checked the list "
     "against the slides. It also suggested asking the teacher in advance whether Lor counts as a vibe-coding platform."),
    ("E1", "Planning: requirements, privacy review and design before code", "2026-11-30T11:55:33",
     "I gave my real facts and a transcript screenshot only to choose subjects. The assistant correctly left "
     "all grades out, generalised my school to the city, and did not link the private hackathon repository. "
     "I checked every project description against my own GitHub and Hugging Face pages. Problem found: its "
     "GitHub integration could not create a repository, so I created it myself."),
    ("E2", "Implementation: first version from the documents (exact initial prompt)", "2026-11-30T12:08:48",
     "This is the exact initial prompt required by T4. The first output worked in all three languages; the "
     "assistant verified it with a browser script and screenshots. It found and fixed the broken phone header "
     "itself. I read all Kazakh and Russian texts afterwards and found nothing to change."),
    ("E3", "Deployment: first upload to InfinityFree", "2026-11-30T12:28:00",
     "I chose to upload the site myself instead of handing over my hosting login. The assistant checked the "
     "live site (HTTPS, headers, 404, Kazakh letters) and noticed that the host answers non-browser clients "
     "with an empty reply, which became a documented hosting limitation."),
    ("E4", "Testing: automated checks, Lighthouse, traceability", "2026-11-30T12:36:20",
     "23 checks in two browsers, locally and on the public URL, plus Lighthouse. I asked it not to fix "
     "anything yet, so defects and test-harness problems were recorded separately. I agree with all four "
     "defects; D-03 (focus order) I would not have noticed myself."),
    ("E5", "Debugging: fixing defects D-01 to D-04", "2026-11-30T12:56:02",
     "Each defect got a root cause, a minimal fix, its own commit and a test that fails on the old code. "
     "I accepted the side effect of the D-03 fix (language selector left of the navigation on desktop) "
     "because keyboard order must follow visual order."),
    ("E6", "Review: independent agentic code review", "2026-11-30T13:06:13",
     "The reviewer was a separate session with a different model (openai/gpt-6.2-sol) that had not seen "
     "this conversation. All 12 findings were reproduced before I decided. I accepted 9, corrected 2 and "
     "rejected 1 (R-09), see the decision table in 01_Report section 4.4a."),
    ("E7", "Refactoring and fixes after the review", "2026-11-30T13:19:04",
     "build.py was refactored (value-type checks, staged build) with unit tests, and the output stayed "
     "byte-identical. For the rejected R-09 the assistant measured the suggested fix (layout shift 0.13-0.19 "
     "on phones) instead of just arguing, which is the evidence I used for rejecting it."),
]
END = "2026-11-30T13:39:00"
REVIEWER = "05b26b7d-b8e1-5870-8804-19cf1088f550"  # only this sub-agent's report is part of an exchange  # later messages belong to packaging, not to the exchanges above


def load(path):
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    return rows


def text_of(message):
    parts = []
    for c in message["content"]:
        if "text" in c:
            parts.append(c["text"])
        elif "file_ref" in c:
            f = c["file_ref"]
            name = f.get("filename") or f.get("media_type", "file")
            if f.get("media_type", "").startswith("image/"):
                parts.append(f"[attached image: {name} — not reproduced]")
            else:
                parts.append(f"[attached file: {name}]")
    return "\n".join(parts)


def model_of(rows):
    models = Counter()
    for r in rows:
        meta = r["event"].get("provider_metadata_json")
        if meta:
            try:
                models[json.loads(meta).get("providerModelId", "?")] += 1
            except json.JSONDecodeError:
                pass
    return ", ".join(m for m, _ in models.most_common())


def collect(rows, start, end):
    """Owner prompts, assistant texts, sub-agent reports and tool-call count between two timestamps."""
    items, tools = [], 0
    for r in rows:
        t, e = r["recorded_at"], r["event"]
        if not (start <= t < end):
            continue
        if "tool_result" in e:
            tools += 1
        if "message" not in e:
            continue
        m = e["message"]; src = m.get("source", {})
        if m["role"] == "MESSAGE_ROLE_USER" and not src:
            items.append(("prompt", t, text_of(m)))
        elif m["role"] == "MESSAGE_ROLE_USER" and "sub_agent" in src and REVIEWER in text_of(m):
            items.append(("subagent", t, text_of(m)))
        elif m["role"] == "MESSAGE_ROLE_ASSISTANT":
            items.append(("reply", t, text_of(m)))
    return items, tools


def block(kind, t, body):
    label = {"prompt": "Owner prompt (exact)", "reply": "Assistant response", "subagent": "Reviewer agent report (delivered to the assistant)"}[kind]
    return f'<div class="msg {kind}"><div class="who">{label} · {t[:19].replace("T", " ")} UTC</div><pre>{html.escape(body)}</pre></div>'


def main():
    main_path, review_path, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    rows, review = load(main_path), load(review_path)
    starts = [x[2] for x in EXCHANGES] + [END]
    parts = []
    toc = []
    for i, (eid, phase, start, evaluation) in enumerate(EXCHANGES):
        items, tools = collect(rows, start, starts[i + 1])
        toc.append(f"<li><b>{eid}</b> {html.escape(phase)}</li>")
        body = "".join(block(*it) for it in items if it[2].strip())
        parts.append(f'<section><h2>{eid}. {html.escape(phase)}</h2>'
                     f'<p class="meta">Tool: Lor (Mirendil) agent · model: {html.escape(model_of(rows))} · '
                     f'{tools} tool actions (shell, file edits, browser) between prompt and final reply; '
                     f'resulting commits are listed in the repository history.</p>{body}'
                     f'<div class="eval"><b>Owner\'s evaluation.</b> {html.escape(evaluation)}</div></section>')
    # The reviewer's own session: the brief it received and its final report.
    r_items, r_tools = collect(review, "0", "9")
    r_prompts = [it for it in r_items if it[0] == "prompt"]
    r_replies = [it for it in r_items if it[0] == "reply" and it[2].strip()]
    rev = "".join(block(*it) for it in r_prompts[:1] + r_replies[-1:])
    parts.append(f'<section><h2>Appendix. Reviewer session (E6), its own log</h2>'
                 f'<p class="meta">Separate Lor session · model: {html.escape(model_of(review))} · {r_tools} tool actions · '
                 f'read-only (repository unchanged afterwards).</p>{rev}</section>')
    log = (ROOT / "evidence" / "ai-log.md").read_text(encoding="utf-8")
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>03 AI Evidence</title><style>
@page {{ size: A4; margin: 16mm 14mm; }}
body {{ font: 10.5pt/1.45 "Noto Sans", "DejaVu Sans", Arial, sans-serif; color: #111; }}
h1 {{ font-size: 20pt; margin: 0 0 4pt; }} h2 {{ font-size: 13.5pt; margin: 18pt 0 4pt; break-after: avoid; border-bottom: 1px solid #999; }}
.meta {{ color: #444; font-size: 9pt; }} .msg {{ margin: 8pt 0; border-left: 3px solid #bbb; padding-left: 8pt; }}
.msg.prompt {{ border-color: #b07a1c; }} .msg.subagent {{ border-color: #2b6cb0; }}
.who {{ font-weight: 600; font-size: 9pt; color: #333; }}
pre {{ white-space: pre-wrap; word-wrap: break-word; font: 9pt/1.4 "DejaVu Sans Mono", monospace; margin: 2pt 0; }}
.eval {{ background: #f3f3f3; padding: 6pt 8pt; margin-top: 8pt; break-inside: avoid; }}
table {{ border-collapse: collapse; font-size: 7.5pt; }} td, th {{ border: 1px solid #aaa; padding: 3pt; vertical-align: top; }}
section {{ break-before: page; }} section:first-of-type {{ break-before: auto; }}
</style></head><body>
<h1>03 · AI Evidence — TSIS #01 personal website</h1>
<p>Student: Salim Tokhtobayev (KBTU, SITE, Information Systems) · Site: https://24b070520.infinityfreeapp.com ·
Repository: https://github.com/salyamq/personal-website</p>
<p><b>Vibe-coding platform / tools:</b> Lor (Mirendil) AI agent, model {html.escape(model_of(rows))}; independent reviewer:
separate Lor session, model {html.escape(model_of(review))}. All exchanges on 2026-11-30 (times in UTC; Almaty = UTC+5).</p>
<p>Each exchange shows the owner's exact prompt(s), every text reply of the assistant in full, and the owner's evaluation.
Tool output, system instructions and memory notes are omitted; attached images are listed but not reproduced
(the transcript screenshots contain grades). The AI-use record table is at the end.</p>
<ol>{''.join(toc)}</ol>
{''.join(parts)}
<section class="log"><h2>AI-use record (evidence/ai-log.md)</h2>{markdown.markdown(log, extensions=["tables"])}</section>
</body></html>"""
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "evidence.html"
        src.write_text(page, encoding="utf-8")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", src.as_uri()], check=True, capture_output=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
