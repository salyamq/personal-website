# TSIS #01 — checklist against the brief (deadline 2026-12-06 23:59:59, Asia/Almaty assumed)

Owner legend: [L] Lor drafts/does, [U] user must do personally, [L+U] Lor drafts, user decides/edits.

## T1 Requirements & Agile plan
- [x] [L+U] Audience, goals, scope, constraints, risks, exclusions (before code)
- [x] [L] >=8 FR, >=6 NFR (responsive, usability, a11y, privacy, security, perf, maintainability)
- [x] [L] >=6 user stories, Given/When/Then, IDs FR-xx NFR-xx US-xx AC-xx
- [x] [L] Prioritized backlog, >=2 iterations, change log per checkpoint/self-review

## T2 Content, privacy, ethics
- [x] [U] Real facts about the user (no invented claims)
- [x] [L+U] Content inventory KK/RU/EN; source+owner of every photo/icon/external item
- [x] [L+U] Each personal detail classified public/private/omitted
- [x] [L] Risk assessment: oversharing, copyright, false claims, AI bias, account security
- [x] [U] Contact method without unnecessary personal data

## T3 Design & UML
- [x] [L] Sitemap, low-fi wireframes desktop+mobile
- [x] [L] Use-case/sequence diagram + component/class diagram (Mermaid source)
- [x] [L] Architecture, navigation, language switching, storage
- [x] [L] >=2 design decisions with trade-offs; license every reused component

## T4 Implementation
- [x] [U] Exact initial prompt (user's words) + first usable output saved
- [x] [L] Semantic HTML, maintainable CSS, JS; content separate (i18n JSON)
- [x] [U] GitHub repo under user's account; meaningful commits
- [x] [L] README.md + AGENTS.md (scope, commands, conventions, AC)
- [x] [L] Clean-up: no unused code, placeholders, secrets, packages

## T5 Three languages
- [x] [L] Full KK/RU/EN: content, nav, buttons, validation msgs, metadata
- [x] [L] Switch language from every page without getting lost
- [x] [L] lang attribute, UTF-8; check Kazakh letters on deployed site
- [x] [U] User reviews translations (esp. Kazakh)

## T6 Testing, security, quality
- [x] [L] Traceability table AC -> test -> result
- [x] [L] >=12 tests: nav, lang switch, responsive, links, forms, a11y, browsers, errors, deployed
- [x] [L] Automated checks (link check, HTML validation, Lighthouse/axe)
- [x] [U] Manual test with >=1 other person; defects + fixes recorded
- [x] [L] Security review: HTTPS, input validation, secrets, graceful failure, backups

## T7 AI workflow & agentic review
- [x] [L] >=6 exchanges (planning, impl, testing, debugging, refactoring, review), tool+model names
- [x] [L] Context engineering (requirements, repo map, constraints in prompts)
- [x] [L] Agent review vs requirements/security/a11y/maintainability
- [x] [U] Decide: >=3 accepted, 1 corrected, 1 rejected, with reasons+evidence

## T8 Deployment & launch
- [x] [U] InfinityFree account + free subdomain (sign-up/captcha)
- [x] [L] Upload via File Manager/FTP; HTTPS
- [x] [L] Test public URL: languages, nav, assets, forms, mobile
- [x] [L] Tag release; URL, final commit, launch date, screenshots, hosting limits
- [ ] [L+U] Reflection 400-600 words (user's voice) — AI draft in docs/05-launch.md, owner to rewrite

## Required content
- [x] Home + intro + language selector; Education (KBTU, major, school); subjects/portfolio
- [x] Hobbies, achievements, extracurricular; projects; future plans
- [x] Contact/professional links + privacy statement; a11y nav, titles, alt, responsive

## Submission (exact names)
- [x] 01_Report.pdf  - [x] 02_Source (repo link)  - [x] 03_AI_Evidence.pdf (owner to read evaluations)
- [x] 04_Demo.txt  - [x] 05_presentation.pptx
- [ ] [U] Ask teacher in advance whether Lor counts as the vibe-coding platform
- [ ] [U] Submit; [U] be able to explain code/architecture/security at the demo
