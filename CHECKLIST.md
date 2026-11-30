# TSIS #01 — checklist against the brief (deadline 2026-12-06 23:59:59, Asia/Almaty assumed)

Owner legend: [L] Lor drafts/does, [U] user must do personally, [L+U] Lor drafts, user decides/edits.

## T1 Requirements & Agile plan
- [ ] [L+U] Audience, goals, scope, constraints, risks, exclusions (before code)
- [ ] [L] >=8 FR, >=6 NFR (responsive, usability, a11y, privacy, security, perf, maintainability)
- [ ] [L] >=6 user stories, Given/When/Then, IDs FR-xx NFR-xx US-xx AC-xx
- [ ] [L] Prioritized backlog, >=2 iterations, change log per checkpoint/self-review

## T2 Content, privacy, ethics
- [ ] [U] Real facts about the user (no invented claims)
- [ ] [L+U] Content inventory KK/RU/EN; source+owner of every photo/icon/external item
- [ ] [L+U] Each personal detail classified public/private/omitted
- [ ] [L] Risk assessment: oversharing, copyright, false claims, AI bias, account security
- [ ] [U] Contact method without unnecessary personal data

## T3 Design & UML
- [ ] [L] Sitemap, low-fi wireframes desktop+mobile
- [ ] [L] Use-case/sequence diagram + component/class diagram (Mermaid source)
- [ ] [L] Architecture, navigation, language switching, storage
- [ ] [L] >=2 design decisions with trade-offs; license every reused component

## T4 Implementation
- [ ] [U] Exact initial prompt (user's words) + first usable output saved
- [ ] [L] Semantic HTML, maintainable CSS, JS; content separate (i18n JSON)
- [ ] [U] GitHub repo under user's account; meaningful commits
- [ ] [L] README.md + AGENTS.md (scope, commands, conventions, AC)
- [ ] [L] Clean-up: no unused code, placeholders, secrets, packages

## T5 Three languages
- [ ] [L] Full KK/RU/EN: content, nav, buttons, validation msgs, metadata
- [ ] [L] Switch language from every page without getting lost
- [ ] [L] lang attribute, UTF-8; check Kazakh letters on deployed site
- [ ] [U] User reviews translations (esp. Kazakh)

## T6 Testing, security, quality
- [ ] [L] Traceability table AC -> test -> result
- [ ] [L] >=12 tests: nav, lang switch, responsive, links, forms, a11y, browsers, errors, deployed
- [ ] [L] Automated checks (link check, HTML validation, Lighthouse/axe)
- [ ] [U] Manual test with >=1 other person; defects + fixes recorded
- [ ] [L] Security review: HTTPS, input validation, secrets, graceful failure, backups

## T7 AI workflow & agentic review
- [ ] [L] >=6 exchanges (planning, impl, testing, debugging, refactoring, review), tool+model names
- [ ] [L] Context engineering (requirements, repo map, constraints in prompts)
- [ ] [L] Agent review vs requirements/security/a11y/maintainability
- [ ] [U] Decide: >=3 accepted, 1 corrected, 1 rejected, with reasons+evidence

## T8 Deployment & launch
- [ ] [U] InfinityFree account + free subdomain (sign-up/captcha)
- [ ] [L] Upload via File Manager/FTP; HTTPS
- [ ] [L] Test public URL: languages, nav, assets, forms, mobile
- [ ] [L] Tag release; URL, final commit, launch date, screenshots, hosting limits
- [ ] [L+U] Reflection 400-600 words (user's voice)

## Required content
- [ ] Home + intro + language selector; Education (KBTU, major, school); subjects/portfolio
- [ ] Hobbies, achievements, extracurricular; projects; future plans
- [ ] Contact/professional links + privacy statement; a11y nav, titles, alt, responsive

## Submission (exact names)
- [ ] 01_Report.pdf  - [ ] 02_Source (repo link)  - [ ] 03_AI_Evidence.pdf
- [ ] 04_Demo.txt  - [ ] 05_presentation.pptx
- [ ] [U] Ask teacher in advance whether Lor counts as the vibe-coding platform
- [ ] [U] Submit; [U] be able to explain code/architecture/security at the demo
