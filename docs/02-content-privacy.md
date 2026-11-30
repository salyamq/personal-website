# 2. Content, privacy and ethics

Source of all personal facts: the owner's own answers in the AI chat on 2026-11-30 (exchange E1 in
03_AI_Evidence) and his public GitHub (github.com/salyamq) and Hugging Face (huggingface.co/salyamq)
profiles, read on 2026-11-30. Nothing else was used.

## 2.1 Content inventory (all three languages)

Status per language: ✔ written and reviewed by owner, ✎ drafted by AI, waiting for owner review, — not applicable.

| Page | Content item | Source | KK | RU | EN |
|------|--------------|--------|----|----|----|
| All | Navigation labels, language names, footer, skip link, menu button | AI draft from requirements | ✎ | ✎ | ✎ |
| All | `<title>` and meta description per page | AI draft | ✎ | ✎ | ✎ |
| Home | Name, one-line role, introduction paragraph, section links | Owner answers | ✎ | ✎ | ✎ |
| Education | KBTU, SITE, Information Systems, 3rd year; school "a school in Almaty" | Owner answers | ✎ | ✎ | ✎ |
| Education | 10 completed subjects + one-line descriptions (no grades) | Owner's transcript screenshot (used only to select subjects; not published, not stored in the repo) | ✎ | ✎ | ✎ |
| Projects | Kazakh tokenizer, smqBERT, Kazakh datasets, KMG Digital hackathon project, MiniLMS, char-level LM, Clewen | Public README files / model cards on GitHub and Hugging Face | ✎ | ✎ | ✎ |
| Activities | KMG Digital hackathon 3rd place, school olympiads (informatics, robotics), KBTU AI team for ICAIC 2026 (Singapore, selection only), NeurIPS 2026 Steerability Challenge with team sLab (no result yet), help preparing ML contests on Kaggle, gym, chess | Owner answers (2026-11-30, exchanges E1–E2) | ✎ | ✎ | ✎ |
| Plans | Master's at KAIST, PhD (KAIST or MIT/Harvard/SNU/NUS), professor + research scientist + own startup | Owner answers | ✎ | ✎ | ✎ |
| Contact | E-mail, GitHub, Hugging Face links; form labels, placeholders, validation messages, success note | Owner answers / AI draft | ✎ | ✎ | ✎ |
| Contact | Privacy statement | AI draft from NFR-04 | ✎ | ✎ | ✎ |
| 404 | Message and links back | AI draft | ✎ | ✎ | ✎ |

### External items, sources and owners

| Item | Source | Owner / licence | Used how |
|------|--------|-----------------|----------|
| Text content | Owner | © Salim Tokhtobayev, all rights reserved | Pages |
| Favicon (letters "ST" in a square) | Written by hand as SVG in this repository | © Salim Tokhtobayev, MIT with the code | Browser tab icon |
| UI icons (menu, arrow, external-link) | Hand-written inline SVG paths in this repository | MIT with the code | Buttons, links |
| Fonts | System font stack of the visitor's device | Not distributed | Typography |
| GitHub, Hugging Face | Linked by URL only; no logos are copied | Trademarks of their owners | Text links |
| Jinja2 (build tool, not shipped to the site) | PyPI | BSD-3-Clause, Pallets | Template rendering at build time |
| Test tools (Playwright/axe-core/Lighthouse/html-validate), dev only | npm | Apache-2.0 / MPL-2.0 / Apache-2.0 / MIT | Automated checks, not deployed |

No photographs, certificates or third-party images are published. No other person is named or shown,
so no third-party permission was needed. Hackathon teammates are not named.

## 2.2 Classification of personal details

| Detail | Class | Reason |
|--------|-------|--------|
| Full name (Salim Tokhtobayev) | Public | Identity of a personal site; already public on GitHub |
| University, school, major, year | Public | Required content |
| High school | Public, generalised to "a school in Almaty" | Exact school name not needed; reduces location data |
| Completed subjects (names only) | Public | Required content |
| Grades, GPA, transcript, student ID | Omitted | Forbidden by the brief; screenshot used only privately to select subjects |
| E-mail address | Public | Single contact channel chosen by the owner |
| GitHub, Hugging Face handles | Public | Evidence of skills |
| LinkedIn, Telegram | Omitted | Owner choice |
| Phone number, home address, date of birth, IIN | Omitted | Private identifiers |
| Photograph | Omitted | Owner choice; avatar replaced by initials |
| Hobbies (gym, chess) | Public | Required content, owner agreed |
| Future plans | Public | Required content, phrased as goals, not as admissions |
| Hackathon teammates' names | Omitted | Other people; no permission requested |
| Private repositories / gated datasets | Omitted (not linked) | Links only when safe to publish |

## 2.3 Privacy and ethical risk assessment

| Risk | What could go wrong | Control |
|------|--------------------|---------|
| Oversharing | Combining school + city + schedule lets strangers locate the owner | School generalised, no photos, no phone/address, no live location or schedule |
| Copyright | Copying logos, photos, templates or text from other sites | All text written for this site, icons hand-made, no templates; reused tools listed with licences above |
| False claims | AI "improves" achievements (adds numbers, places, titles) | Every claim traced to owner input or a public repo (table 2.1); AI-written text reviewed against sources; upcoming ICAIC phrased as selection, not result; plans phrased as goals |
| Bias in generated text | AI text over-praises, uses clichés, or translates Kazakh/Russian with unnatural or gendered phrasing | Plain factual tone required in the prompt; owner reads every language; fixed glossary for recurring terms |
| Account security | Hosting/GitHub account takeover leads to defacement | Unique passwords + 2FA on GitHub and e-mail; InfinityFree password never committed or submitted; FTP credentials kept out of the repo |
| Contact abuse | Published e-mail attracts spam | Only one address published; form uses the visitor's own mail app, so no server endpoint can be abused or leak messages |

## 2.4 Contact method

The site publishes one e-mail address and two professional profiles (GitHub, Hugging Face). The
contact form does not send or store anything on the server: after validation it opens the visitor's
mail application with the message pre-filled (`mailto:`). This keeps the site free of databases and
personal data processing, and the visitor sees exactly what is sent.
