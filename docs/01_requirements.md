# T1. Requirements Baseline and Agile Plan

Project: Vibe-coded personal website of Dautkhan Seitzhapar
Course: Software Engineering, KBTU, TSIS #01
Version: 1.0 (baseline before code generation)

## 1. Target audience

| ID | Audience | What they need |
|----|----------|----------------|
| A-1 | Teacher and teaching assistants | Check every required section, the three languages and the engineering evidence |
| A-2 | Recruiters and team leads (backend internships) | Understand within one minute who I am, what I can do and how to contact me |
| A-3 | Classmates, family, Kazakh- and Russian-speaking visitors | Read the site comfortably in their own language on a phone |

## 2. User goals

- G-1. Learn who the author is: name, study, specialization.
- G-2. See education, completed subjects, skills and projects.
- G-3. Learn about hobbies, achievements and future plans.
- G-4. Read everything in Kazakh, Russian or English and switch at any moment.
- G-5. Contact the author without the site exposing unnecessary personal data.

## 3. Scope

In scope:

- A static multi-page website with 5 pages in 3 languages (15 pages in total), plus a language-selection entry page and a 404 page.
- A contact form with client-side validation that opens the visitor's email app (mailto). No server-side processing.
- Responsive layout for desktop and mobile.
- Deployment to InfinityFree free hosting on a free subdomain over HTTPS.
- A GitHub repository with README.md, AGENTS.md, documentation and diagram sources.

## 4. Constraints

- C-1. Free services only: InfinityFree hosting and a free subdomain, free AI tokens. Nothing is bought.
- C-2. Deadline: 06.12.2026 23:59:59.
- C-3. Individual work. All content must be original and truthful.
- C-4. InfinityFree free hosting serves static files and PHP, but outgoing PHP mail is restricted, so the contact form cannot send email from the server.
- C-5. No private identifiers, home address, phone number, grades or documents may be published.

## 5. Exclusions (out of scope)

- Authentication and private areas. The site holds no private content, so a login would add risk without value.
- Database, CMS, blog, comments.
- Cookies, analytics, advertising, third-party scripts and trackers.
- Custom domain purchase.

## 6. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|----|------|-----------|--------|-----------|
| R-01 | InfinityFree outage or unreachable IP (the dashboard already shows such warnings) | Medium | High | Deploy early (iteration 1), keep the full source on GitHub, record limitations in 04_Demo.txt |
| R-02 | HTTPS certificate for the subdomain is not active in time | Medium | High | Activate SSL right after creating the account; test the https:// URL early |
| R-03 | Wrong or unnatural Kazakh translation | Medium | Medium | Review every string myself; check Kazakh letters (ә, ғ, қ, ң, ө, ұ, ү, һ, і) on the deployed site |
| R-04 | AI inserts invented facts, placeholder text or fake links | High | High | Read all generated files; compare content with the content inventory |
| R-05 | Oversharing personal data | Low | High | Public / private / omitted classification (T2) before coding |
| R-06 | Tight deadline | High | High | Two short iterations; must-have items first |

## 7. Functional requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-01 | The Home page shows the author's photo, name, a short introduction, future plans and buttons to Projects and Contact. | Must |
| FR-02 | Every page has a language switcher (ҚАЗ / РУС / ENG). Switching opens the same page in the chosen language. | Must |
| FR-03 | The Education page shows KBTU, the major, the current year of study and the previous school (Dostyq School, 2024). | Must |
| FR-04 | The Education page lists completed subjects, each with an accurate short description and no grades. | Must |
| FR-05 | The Projects page lists technical skills: Java, Python, FastAPI, Django, Spring Boot, Docker, Git. | Must |
| FR-06 | The Projects page shows the Finance Tracker API project (FastAPI) with a description and the technology stack. (The link to its repository was removed in iteration 2, see D-06 in `04_testing.md`.) | Must |
| FR-07 | The Hobbies & Achievements page shows hobbies (dombra, guitar, boxing), achievements (2nd place, Akbota city mathematics olympiad) and extracurricular activities. | Must |
| FR-08 | Every page has the same navigation menu, and the current page is highlighted. On small screens the menu collapses into a menu button. | Must |
| FR-09 | The Contact page has links to GitHub and email and a contact form (name, message) with validation messages in the current language. A valid form opens the visitor's email app with a pre-filled message. | Must |
| FR-10 | The Contact page and the footer show a short privacy statement. | Must |
| FR-11 | The root URL sends the visitor to the saved language, otherwise to the browser language, otherwise to Kazakh. Links to all three languages are also shown in case JavaScript is off. | Should |
| FR-12 | A custom 404 page offers links back to the Home page in all three languages. | Should |

## 8. Non-functional requirements

| ID | Category | Requirement | How it is measured |
|----|----------|-------------|--------------------|
| NFR-01 | Responsiveness | Layout works from 320 px to 1920 px wide with no horizontal scrolling. | DevTools device mode at 320, 375, 768, 1280, 1920 px; real phone |
| NFR-02 | Usability | Every page can be reached in at most 2 clicks from any page; changing the language takes 1 click. | Manual test, user test with another person |
| NFR-03 | Accessibility | Semantic HTML, alt text on images, a "skip to content" link, visible keyboard focus, text contrast of at least 4.5:1, correct `lang` on every page. | Lighthouse Accessibility ≥ 90, keyboard-only test |
| NFR-04 | Privacy | No date of birth, student ID, phone, home address, grades or documents; the site sets no cookies and has no analytics. The only browser storage is the language choice in localStorage. | Content review against the T2 classification; DevTools Application tab |
| NFR-05 | Security | The site is served only over HTTPS (HTTP redirects to HTTPS); no secrets in the repository; no third-party scripts; external links use `rel="noopener noreferrer"`. | Open http:// URL, check redirect; repository search for secrets |
| NFR-06 | Performance | Each page loads under 300 KB in total; the photo is under 50 KB; no web fonts or frameworks downloaded. | DevTools Network tab, Lighthouse Performance ≥ 85 (mobile) |
| NFR-07 | Maintainability | Texts live in one JSON file per language, separate from HTML templates and CSS; pages are generated by one command (`python build.py`). | Code review; adding a sentence changes only a JSON file |
| NFR-08 | Localization | UTF-8 everywhere; all texts, menu labels, buttons, validation messages, page titles and meta descriptions exist in all three languages. | Automated check in the build script for missing keys; manual review |
| NFR-09 | Compatibility | Works in current Chrome, Firefox, Edge and Safari (iOS). | Manual test in at least 3 browsers |

## 9. User stories and acceptance criteria

US-01. As a recruiter, I want to see who Dautkhan is on the first screen, so that I can quickly decide whether to read further.

- AC-01. Given I open the Home page in any language, when it loads, then I see the photo, the name, the line "3rd-year KBTU student" and buttons to Projects and Contact without scrolling on a 1280 px screen.

US-02. As a Kazakh-speaking visitor, I want to switch the language on any page, so that I can read in my language without losing my place.

- AC-02. Given I am on the English Projects page, when I click "ҚАЗ", then the Kazakh Projects page opens, all visible text is in Kazakh, and the page has `lang="kk"`.
- AC-03. Given I chose Russian earlier, when I open the root URL again, then I am taken to the Russian Home page.

US-03. As a teacher, I want to see the author's education, so that I can check the required content.

- AC-04. Given I open the Education page, then I see KBTU, the major, the 3rd year of study, Dostyq School (2024) and the list of completed subjects with descriptions and no grades.

US-04. As a recruiter, I want to see skills and a real project, so that I can judge the author's experience.

- AC-05. Given I open the Projects page, then I see all 7 skills and the Finance Tracker API card with its description and technology stack. (Changed in iteration 2: the repository link was removed, see D-06.)

US-05. As a visitor, I want to write to the author without him exposing a phone number, so that contact is easy and safe.

- AC-06. Given I am on the Contact page, when I submit the form with empty or too short fields, then I see error messages in the current language next to the fields and nothing is sent.
- AC-07. Given I fill in the form correctly, when I press Send, then my email app opens with the subject and message pre-filled, and nothing is stored on the website.

US-06. As a mobile visitor, I want the site to be comfortable on my phone, so that I can read it on the go.

- AC-08. Given a 375 px wide screen, when I open any page, then the menu collapses into a button, there is no horizontal scrolling and body text is at least 16 px.

US-07. As a keyboard or screen-reader user, I want to use the site without a mouse, so that the site is accessible to me.

- AC-09. Given I use only the Tab key, then I can reach the "skip to content" link, the menu, the language switcher and all buttons with a visible focus outline, and every image has meaningful alt text.

US-08. As a privacy-conscious visitor, I want to know what data the site collects, so that I can trust it.

- AC-10. Given I open any page, then the footer links to a privacy statement saying that the site itself uses no cookies or analytics, that the host may set a technical anti-bot cookie, and that form data is not stored.

US-09. As a visitor, I want to learn about the author's personal life, so that I see more than the technical side.

- AC-11. Given I open the Hobbies & Achievements page, then I see dombra, guitar, boxing and the 2nd place at the Akbota city mathematics olympiad.

US-10. As a visitor who followed a broken link, I want a clear way back, so that I do not get lost.

- AC-12. Given I open a URL that does not exist, then a custom 404 page shows links to the Home page in all three languages.

## 10. Prioritized backlog

| # | Item | Covers | Priority | Iteration |
|---|------|--------|----------|-----------|
| 1 | Requirements, content inventory, privacy review | T1, T2 | Must | 1 |
| 2 | Sitemap, wireframes, UML, architecture | T3 | Must | 1 |
| 3 | Generate v0.1 with AI: templates, CSS, JSON content, build script | FR-01–08 | Must | 1 |
| 4 | Language switcher and root redirect | FR-02, FR-11 | Must | 1 |
| 5 | First deployment to InfinityFree over HTTPS | C-1, R-01, R-02 | Must | 1 |
| 6 | Contact form with validation, privacy statement | FR-09, FR-10 | Must | 2 |
| 7 | 404 page, .htaccess (HTTPS redirect, error page) | FR-12, NFR-05 | Should | 2 |
| 8 | Accessibility and performance fixes (Lighthouse) | NFR-03, NFR-06 | Must | 2 |
| 9 | 12+ tests, user test, traceability table | T6 | Must | 2 |
| 10 | Agentic code review and fixes | T7 | Must | 2 |
| 11 | Release tag v1.0, final deployment, reflection | T8 | Must | 2 |
| 12 | Extra language (e.g. Turkish) | — | Won't (this release) | — |

## 11. Iterations

| Iteration | Dates | Goal | Done when |
|-----------|-------|------|-----------|
| 1 | 05.12.2026 | Requirements, design, first generated version, first deployment | v0.1 opens over HTTPS in all three languages |
| 2 | 06.12.2026 | Contact form, quality, tests, review, release | Definition of Done met; v1.0 tagged and deployed |

## 12. Checkpoint log

No individual teacher supervision checkpoints were held for this project. Each checkpoint below was therefore done as a self-review against the same checkpoint criteria, and the changes it caused are recorded.

| Checkpoint | Date | Feedback received | What changed |
|-----------|------|-------------------|--------------|
| #01 Requirements approval (self-review) | 05.12.2026 00:43 | Scope, public/private content and stories checked against the brief; the PP2 and Web Development descriptions were too general; the English major name did not match the official one | Course descriptions made specific (Python; JavaScript + Django); major translated as "Computer Engineering and Software"; Finance Tracker stack confirmed (FastAPI, JWT done); contact email fixed |
| #02 Design approval (self-review) | 05.12.2026 00:43 | Sitemap, wireframes, UML and the multilingual plan reviewed; risk: InfinityFree restricts PHP mail | Contact form designed as a client-side `mailto:` form (DD-02) |
| #03 Prototype review (self-review) | 05.12.2026 01:19 | v0.1 deployed and opened over HTTPS in all three languages; hosting limitations found: DNS error on account creation, automatic SSL for free subdomains, Upload & Unzip only inside `htdocs` | README deployment steps corrected; launch evidence saved in `docs/evidence/` |
| #04 Quality review (self-review) | 05.12.2026 11:10 | Executed tests found defects D-01…D-06; traceability table completed | D-01…D-05 fixed; D-06 resolved by removing the link to the private repository (FR-06, AC-05 updated) |
| #05 Launch review (self-review) | 05.12.2026 17:45 | Agentic code review R-01…R-08; manual live checks and user test done | R-01, R-02 (corrected), R-03, R-05, R-06, R-07 applied; R-04, R-08 rejected; release v1.0 tagged |
