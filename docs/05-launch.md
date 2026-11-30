# 5. Deployment, launch evidence and reflection

## 5.1 Launch record

| Item | Value |
|------|-------|
| Public URL | https://24b070520.infinityfreeapp.com |
| Hosting | InfinityFree free plan, free subdomain `24b070520.infinityfreeapp.com`, free SSL; nothing was bought |
| Upload method | InfinityFree File Manager → `htdocs/` → Upload & Unzip of the build archive (done by the owner) |
| First deployment | 2026-11-30 (prototype, CP-03) |
| Re-deployments | 2026-11-30 after defect fixes D-01…D-04; 2026-11-30 after the review fixes R-01…R-12 |
| Released source | git tag `v1.0` on `main`; the exact uploaded files are on the `deploy` branch |
| Final commit | recorded in `04_Demo.txt` (the tag points to it) |
| Deployed checks | 27/27 automated checks pass on the public URL in Chrome 158 and Firefox 159 (2026-11-30); manual check by a second person: no defects |

Screenshots of every page in all three languages, desktop (1366 px) and phone (390 px), the open
mobile menu, the contact-form validation and the 404 page: `evidence/screenshots/final/`
(40 files, taken from the public URL by `tools/screenshots.py`).

## 5.2 Hosting limitations

| Limitation | Effect | Handling |
|------------|--------|----------|
| The free host answers non-browser clients (e.g. `curl` without a browser User-Agent) with an empty reply | Simple link checkers and some bots cannot read the site | Tests run in real browsers; documented |
| Occasional slow responses from the free server | One test request timed out after 30 s once (deployed round 2); a rerun passed | Tests retry navigation; documented |
| PHP `mail()` is not available on the free plan | The site cannot send e-mail itself | Contact form opens the visitor's mail app (DD-2) |
| No deployment pipeline (File Manager / FTP only) | Every release is uploaded by hand | One archive per release; `deploy` branch keeps the exact files |
| Free subdomain only | The address contains the student ID instead of a personal domain | Accepted; a custom domain is optional in the brief |

## 5.3 Reflection

> Draft prepared by the AI assistant from the project record, for the owner to rewrite in his own
> words before submission.

At the start I expected "vibe coding" to mean typing one prompt and getting a website. The first
prompt did produce a working three-language site in one step, but it was written against a
requirements document, a privacy review and a design that I had prepared before any code existed.
Those documents turned out to be the part that mattered most: because every page, button and
message had an ID and an acceptance criterion, I could check the generated code instead of just
liking how it looked.

Between the first prompt and the launch the site changed in small but real ways. The first
screenshots showed the phone header breaking into three rows, so the menu button became an icon.
The first test round, 23 automated checks in Chrome and Firefox plus Lighthouse, found four defects
that "looked fine" to me: a 32-pixel tap target, relative `hreflang` links that search engines
ignore, keyboard focus jumping right-to-left in the header, and a menu button that did not show it
could close the menu. Each fix got its own commit and a test that fails on the old code. Then an
independent AI reviewer, which had not seen my conversation, found twelve more issues. I accepted
nine, changed two, and rejected one. Rejecting it was the most useful lesson: the suggested fix
sounded reasonable, but measuring it showed it would make the page jump on every phone (layout
shift 0.13–0.19), so evidence beat the suggestion.

What I verified myself: every personal fact on the site comes from me or my public repositories,
no grades or private data are published, all three languages were read by me, the Kazakh letters
render on the hosted site, all links work, HTTPS and the security headers are active, and a friend
tested the site on his phone without finding problems. What the AI did was write most of the code,
the tests and the first drafts of the documents; what I did was set the scope and content, make
the decisions, and check the results.

Remaining limitations: the free host blocks non-browser clients and is sometimes slow; the contact
form depends on the visitor having a mail app; Safari and real iPhones were not tested; and the
translations were checked by me rather than by a professional translator.

The next improvement would be a small serverless contact endpoint with spam protection, so that
messages arrive even without a mail app, and testing on Safari/iOS. After that, I would like to add
short write-ups for each project, because the project list is the part of the site that will grow
as I continue with Kazakh NLP research.
