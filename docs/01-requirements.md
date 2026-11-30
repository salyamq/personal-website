# 1. Requirements baseline and Agile plan

Project: personal website of Salim Tokhtobayev (KBTU, SITE, Information Systems, 3rd year).
Version: baseline v1.0, written 2026-11-30 before any code was generated.

## 1.1 Target audience

| ID | Audience | What they want from the site |
|----|----------|------------------------------|
| A1 | Course teacher (TSIS #01 assessor) | Check required content, three languages, engineering evidence |
| A2 | Admissions / research labs (e.g. KAIST graduate admissions, professors) | Who Salim is, research direction (Kazakh NLP, ML), proof of work |
| A3 | Hackathon / competition organisers and teammates | Skills, past results, how to reach him |
| A4 | Classmates and KBTU staff | Major, subjects, activities |

Visitors read Kazakh, Russian or English and use both phones and laptops.

## 1.2 User goals

- G1. Understand in under 30 seconds who Salim is and what he works on.
- G2. Read the whole site in their own language and switch language at any time.
- G3. Open real projects (GitHub, Hugging Face) to verify skills.
- G4. Contact Salim without him exposing a phone number or address.

## 1.3 Scope

In scope: a static, multi-page, three-language (KK / RU / EN) personal website with Home, Education,
Projects, Activities, Plans and Contact pages, a 404 page, a contact form that composes an e-mail
(no server storage), hosting on an InfinityFree free subdomain over HTTPS, and all engineering
documentation required by TSIS #01.

## 1.4 Constraints

- C1. Hosting: InfinityFree free plan and free subdomain only; nothing paid (no host, domain or AI subscription).
- C2. InfinityFree free plan blocks PHP `mail()` and outbound SMTP is unreliable, so the site cannot send e-mail server-side.
- C3. Deadline 2026-12-06 23:59:59 (Asia/Almaty); one developer; no resubmission.
- C4. Must be built through a documented vibe-coding workflow (AI assistant: Lor, model Claude).
- C5. Only truthful information supplied by the owner; no grades, documents, phone, address or private identifiers.

## 1.5 Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|----|------|-----------|--------|------------|
| R1 | Kazakh translation is wrong or unnatural | Medium | High (untranslated / misleading text = incomplete requirement) | Owner (native context) reviews every KK string; glossary of fixed terms |
| R2 | AI-generated text invents claims (awards, numbers) | Medium | High | Every claim traced to owner input or a public repository; review step in T7 |
| R3 | InfinityFree outage, suspension or slow SSL issuance | Medium | High | Deploy early (iteration 1); keep the repository as backup; record limitations |
| R4 | Oversharing personal data | Low | High | Data classification table (T2); no phone/address/grades/photo |
| R5 | Site looks too similar to another student's site | Low | Critical (course failure) | Own content, own visual design written from scratch, no templates |
| R6 | Broken links / missing assets after upload | Medium | Medium | Automated link check on the built site and on the deployed URL |

## 1.6 Exclusions (out of scope)

- Authentication / private area (optional in the brief; not needed because no private content is published).
- Blog, CMS, database, comments, analytics, cookies, third-party trackers, web fonts from CDNs.
- Personal photographs (owner decision), grades, transcripts, certificates as files.
- Custom paid domain.

## 1.7 Functional requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | The Home page shows the owner's name, a one-paragraph introduction, current study (KBTU, SITE, Information Systems) and links to every main section. | Must |
| FR-02 | Every page has a language selector (Қазақша / Русский / English); choosing a language opens the **same page** in that language. | Must |
| FR-03 | The site root (`/`) opens the visitor's language: the last choice saved on this device, otherwise the browser language, otherwise English. A visible manual choice is always available, also without JavaScript. | Must |
| FR-04 | The Education page shows KBTU, school (SITE), major (Information Systems), year of study and the previous high school (city level). | Must |
| FR-05 | The Education page lists selected completed subjects with a short, accurate description of each, without grades. | Must |
| FR-06 | The Projects page lists the owner's public projects; each has a description, tools used and a working link to GitHub or Hugging Face. | Must |
| FR-07 | The Activities page shows achievements (hackathon result, olympiads, KBTU AI team), extracurricular activities and hobbies. | Must |
| FR-08 | The Plans page describes future study and career plans. | Must |
| FR-09 | The Contact page offers an e-mail address, GitHub and Hugging Face links, and a contact form (name, e-mail, message) that validates input in the current language and opens the visitor's mail app with the message pre-filled. | Must |
| FR-10 | A short privacy statement is reachable from every page (footer link) and explains what the site does and does not collect. | Must |
| FR-11 | A request for a non-existent URL returns a 404 page that offers links back to the Home page in all three languages. | Should |
| FR-12 | The main navigation highlights the current page and collapses into a menu button on small screens. | Should |

**Main and utility pages.** "Every page" in FR-02, FR-10, FR-12, AC-05, AC-14 and AC-15 means the
18 main pages (6 pages × 3 languages). The root language chooser (`/`) and the shared 404 page are
utility pages: they show all three languages at once, mark each part with its own `lang`, and link to
the Home page of each language, so they have no navigation bar, language selector, footer or skip
link (clarified after review R-07, 2026-11-30).

## 1.8 Non-functional requirements

| ID | Category | Requirement (measurable) |
|----|----------|--------------------------|
| NFR-01 | Responsiveness | Every page is usable from 320 px to 1920 px wide: no horizontal scrolling at 320 and 360 px; standalone tap targets (buttons, navigation, language links, links that are the only content of a line) at least 44×44 px on phones. Links inside running text are exempt, as in the WCAG 2.5.5 inline exception (changed after review R-04, 2026-11-30). |
| NFR-02 | Usability | On tablets and desktops every main page is reachable in 1 click from any other page (navigation bar); on phones in at most 2 actions (open the menu, choose the page). Changing the language takes 1 click on every screen size (reworded after review R-08, 2026-11-30). |
| NFR-03 | Accessibility | WCAG 2.1 AA basics: text contrast ≥ 4.5:1, full keyboard operation with visible focus, a "skip to content" link, alt text for every meaningful image, form fields with labels, animations disabled when `prefers-reduced-motion` is set; axe-core reports 0 serious/critical violations. |
| NFR-04 | Privacy | No phone, address, grades, documents, photos or private identifiers are published; no cookies, analytics, trackers or third-party requests (fonts, CDNs); the language preference is the only stored data (localStorage, on the visitor's device). |
| NFR-05 | Security | The site is served only over HTTPS (HTTP redirects to HTTPS); no secrets in the repository; form input is validated and never inserted into the page as HTML; security headers (Content-Security-Policy, X-Content-Type-Options, Referrer-Policy, X-Frame-Options) are set where the host allows. |
| NFR-06 | Performance | No JavaScript framework; each page with its CSS and JS weighs under 100 KB uncompressed; Lighthouse Performance ≥ 90 on mobile emulation for the local build. |
| NFR-07 | Maintainability | All visible text lives in one content file per language, separate from templates and styles; the whole site is built with one command; README.md and AGENTS.md describe structure, commands and conventions. |
| NFR-08 | Localisation | UTF-8 everywhere; correct `lang` attribute and translated `<title>` / meta description on every page; `hreflang` alternates; identical structure across languages; Kazakh-specific letters (Ә Ғ Қ Ң Ө Ұ Ү Һ І) render on the deployed site. |

## 1.9 User stories and acceptance criteria

**US-01 — First impression.** As an admissions officer (A2), I want to see who Salim is and what he works on on the first screen, so that I can decide whether to read further.
- AC-01. Given I open the Home page on a laptop, when the page loads, then the name, study programme and a one-paragraph introduction are visible without scrolling. (FR-01)
- AC-02. Given I am on the Home page, when I look at the navigation, then links to Education, Projects, Activities, Plans and Contact are present. (FR-01, NFR-02)

**US-02 — Language switching.** As a Kazakh-speaking visitor, I want to switch the language on any page without losing my place, so that I can read comfortably.
- AC-03. Given I am on the Projects page in English, when I choose "Қазақша", then the Projects page opens in Kazakh. (FR-02)
- AC-04. Given I chose Russian earlier on this device, when I open the site root again, then the Russian Home page opens. (FR-03)
- AC-05. Given any page in any language, when I inspect it, then the `<html lang>` value, `<title>` and meta description are in that language, and no text of the page remains in another language (except proper names and links). (FR-02, NFR-08)

**US-03 — Mobile visitor.** As a visitor on a phone, I want the site to fit my screen, so that I can read it without zooming.
- AC-06. Given a 360 px wide screen, when I open any page, then there is no horizontal scrolling and the text is readable without zooming. (NFR-01)
- AC-07. Given a 360 px wide screen, when I press the menu button, then the navigation opens, and choosing a page navigates to it. (FR-12)

**US-04 — Education check.** As the course teacher (A1), I want to see KBTU, the major, the previous school and completed subjects, so that I can confirm the required content.
- AC-08. Given I open the Education page, when I read it, then KBTU, SITE, Information Systems, the year of study and the previous school are shown. (FR-04)
- AC-09. Given I open the Education page, when I read the subject list, then each subject has a short description and no grade, score or GPA appears anywhere on the site. (FR-05, NFR-04)

**US-05 — Proof of work.** As a hackathon organiser (A3), I want to open Salim's real projects, so that I can verify his skills.
- AC-10. Given I open the Projects page, when I click any project link, then it opens an existing public GitHub or Hugging Face page (HTTP 200). (FR-06)
- AC-11. Given I open the Activities page, when I read it, then the KMG Digital hackathon result, school olympiads, the KBTU AI team and hobbies are listed. (FR-07)

**US-06 — Contact.** As a potential collaborator, I want to send Salim a message, so that I can propose a project.
- AC-12. Given the Contact page, when I submit the form with an empty or invalid field, then the form is not sent and an error message in the current language is shown next to the field. (FR-09)
- AC-13. Given the Contact page, when I submit valid data, then my mail app opens with Salim's address, a subject and my message pre-filled, and nothing is stored by the website. (FR-09, NFR-04)
- AC-14. Given any page, when I follow the footer privacy link, then the privacy statement in the current language explains what is and is not collected. (FR-10)

**US-07 — Keyboard and screen-reader user.** As a visitor who cannot use a mouse, I want to navigate with the keyboard, so that I can use the whole site.
- AC-15. Given any page, when I press Tab first, then a "skip to content" link appears, and every interactive element is reachable with a visible focus outline. (NFR-03)
- AC-16. Given any page, when axe-core runs, then it reports no serious or critical violations. (NFR-03)

**US-08 — Wrong address.** As a visitor who followed a broken link, I want a helpful page, so that I do not leave the site.
- AC-17. Given I request a URL that does not exist, when the server responds, then a 404 page with links to the Home page in KK, RU and EN is shown. (FR-11)

**US-09 — Secure, fast site.** As any visitor, I want the site to load fast and securely.
- AC-18. Given I open `http://` of the site, when the page loads, then I am redirected to `https://` and the certificate is valid. (NFR-05)
- AC-19. Given the built site, when Lighthouse (mobile) runs on the Home page, then Performance ≥ 90 and each page is under 100 KB. (NFR-06)

## 1.10 Prioritised backlog

Estimates in hours (h). Priority: MoSCoW.

| # | Item | Covers | Priority | Est. | Iteration |
|---|------|--------|----------|------|-----------|
| B-01 | Requirements, stories, backlog (this document) | T1 | Must | 1.5 | 1 |
| B-02 | Content inventory, data classification, ethics review | T2 | Must | 1 | 1 |
| B-03 | Sitemap, wireframes, UML, architecture, decisions | T3 | Must | 1.5 | 1 |
| B-04 | Repository, README, AGENTS.md, build script | T4, NFR-07 | Must | 1 | 1 |
| B-05 | Page templates + styles + three content files | FR-01…FR-10, T5 | Must | 3 | 1 |
| B-06 | Language selector, root language detection | FR-02, FR-03 | Must | 1 | 1 |
| B-07 | Contact form with localised validation | FR-09 | Must | 1 | 1 |
| B-08 | First deployment to InfinityFree (prototype) | T8, R3 | Must | 1 | 1 |
| B-09 | Automated checks: links, HTML, axe, Lighthouse, privacy grep | T6 | Must | 1.5 | 2 |
| B-10 | Agentic code review and fixes | T7 | Must | 1.5 | 2 |
| B-11 | Manual test with another person, fix defects | T6 | Must | 1 | 2 |
| B-12 | Owner translation review (KK first) | T5, R1 | Must | 1 | 2 |
| B-13 | 404 page, security headers, HTTPS redirect | FR-11, NFR-05 | Should | 0.5 | 2 |
| B-14 | Subtle animations respecting reduced motion | Enhancement | Could | 0.5 | 2 |
| B-15 | Final deployment, tag, evidence, report, slides | T8, package | Must | 3 | 2 |
| B-16 | Authentication / private area | optional | Won't | — | — |

## 1.11 Iterations and checkpoint log

- **Iteration 1 (2026-11-30 → 12-02):** B-01…B-08 — documented baseline, working three-language prototype, first deployment.
- **Iteration 2 (12-03 → 12-06):** B-09…B-15 — testing, review, corrections, launch.

The brief lists five teacher supervision checkpoints. No live approval sessions were scheduled for
this TSIS, so each checkpoint was held as a self-review against the same checklist, and the
changes it caused are recorded below (filled in as the work progresses).

| Checkpoint | Date | Reviewed | Changes made after it |
|------------|------|----------|-----------------------|
| CP-01 Requirements | 2026-11-30 | Scope, public/private content, stories, criteria, backlog | Owner confirmed the name spelling (Салим Тохтобаев in KK and RU) and the ICAIC wording; added NeurIPS 2026 Steerability Challenge (no result yet) and Kaggle contest work to FR-07 content |
| CP-02 Design | 2026-11-30 | Sitemap, wireframes, UML, architecture, multilingual plan | First screenshots showed the mobile header wrapping into three rows; the menu button became icon-only and the brand name is hidden below 480 px so brand, language switch and menu fit on one row (NFR-01) |
| CP-03 Prototype | 2026-11-30 | First deployed version, repo structure, risks | Deployed to https://24b070520.infinityfreeapp.com (owner uploaded via File Manager → Upload & Unzip). Found: host returns an empty reply to non-browser clients (risk R6: link checks must use a real browser user agent); a stray `personal-website-deploy/` folder from the GitHub archive was left in htdocs (to be removed by the owner). Added a `deploy` branch holding the exact uploaded files |
| CP-04 Quality | 2026-11-30 | Traceability, tests, defects, agentic review | Test round 1 (23 automated checks × 4 runs, Lighthouse, manual checks) found D-01…D-04. Fixed each in its own commit: brand tap target (6eb2a30), absolute hreflang (11e00bc), header focus order with new check T24 (fe53165), menu close icon (fefe7d6). Round 2: all checks pass locally in Chrome and Firefox. Independent agent review (R-01…R-12, see docs/04-testing.md 4.4a): owner accepted 9, corrected 2 (R-04 inline-link exemption, R-10 type check + staged build), rejected 1 (R-09, measured layout shift); fixed in 11 commits b687004…40e0395 with new checks T25–T27 and build unit tests; round 3: all pass |
| CP-05 Launch | 2026-11-30 | Public URL, evidence, reflection, demo | Re-deployed the reviewed build; 27/27 automated checks pass on the public URL in Chrome and Firefox; manual phone test by a second person found no defects; final screenshots, reflection and submission files produced; release tagged `v1.0` |
