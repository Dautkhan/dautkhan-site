# T2. Content, Privacy and Ethical Review

The full texts in Kazakh, Russian and English are in `content_texts.md`. This document lists every content item, where it comes from, who owns it and whether it is published.

## 1. Content inventory

KK / RU / EN: ✔ = the text exists in that language.

| ID | Item | Page | KK | RU | EN | Source | Owner |
|----|------|------|----|----|----|--------|-------|
| CI-01 | Name: Дәуітхан Сейтжапар / Dautkhan Seitzhapar | All | ✔ | ✔ | ✔ | Author | Author |
| CI-02 | Portrait photo (`assets/img/photo.webp`, `photo.jpg`) | Home | alt ✔ | alt ✔ | alt ✔ | Author's own portrait photo, cropped and compressed | Author |
| CI-03 | Short introduction, age (19) | Home | ✔ | ✔ | ✔ | Written by the author, edited with AI | Author |
| CI-04 | Future plans | Home | ✔ | ✔ | ✔ | Author | Author |
| CI-05 | University: KBTU, major, 3rd year | Education | ✔ | ✔ | ✔ | Author | Author |
| CI-06 | Previous school: Dostyq School, graduated 2024 | Education | ✔ | ✔ | ✔ | Author | Author |
| CI-07 | Completed subjects with descriptions (6 subjects) | Education | ✔ | ✔ | ✔ | Author's list; descriptions written with AI and checked by the author | Author |
| CI-08 | Skills list (7 items) | Projects | ✔ | ✔ | ✔ | Author | Author |
| CI-09 | Finance Tracker API description and GitHub link | Projects | ✔ | ✔ | ✔ | Author's own public repository | Author |
| CI-10 | Hobbies: dombra, guitar, boxing | Hobbies | ✔ | ✔ | ✔ | Author | Author |
| CI-11 | Achievement: 2nd place, Akbota city mathematics olympiad | Hobbies | ✔ | ✔ | ✔ | Author | Author |
| CI-12 | Extracurricular: self-study of backend development through personal projects | Hobbies | ✔ | ✔ | ✔ | Author | Author |
| CI-13 | Contact: email bbdavi@icloud.com, GitHub profile github.com/Dautkhan | Contact | ✔ | ✔ | ✔ | Author | Author |
| CI-14 | Privacy statement | Contact, footer | ✔ | ✔ | ✔ | Author | Author |
| CI-15 | UI texts: menu, buttons, form labels, validation messages, page titles, meta descriptions | All | ✔ | ✔ | ✔ | Written with AI, reviewed by the author | Author |
| CI-16 | "DS" text monogram and favicon (`assets/img/favicon.svg`) | All | — | — | — | Created for this project | Author |
| CI-17 | Fonts | All | — | — | — | System font stack only; nothing downloaded | — |

There are no photographs, certificates or texts of other people on the site, so no third-party permission is needed. No third-party icons, fonts or code libraries are used.

Note on cookies: the site itself sets no cookies. InfinityFree may set a technical anti-bot cookie on the visitor's first request; this is stated honestly in the privacy statement.

## 2. Classification of personal details

| Detail | Decision | Reason |
|--------|----------|--------|
| Name and surname | Public | Needed to identify the portfolio owner |
| Portrait photo | Public | My own photo, published by my choice; no other people in it |
| Age (19) | Public | General information, not an identifier |
| Full date of birth | Omitted | Personal identifier, can be used for identity fraud |
| Place of birth, home address | Omitted | Not needed; a security risk |
| Student ID | Omitted | Private identifier (the hosting subdomain will not use it either) |
| Phone number | Omitted | The assignment forbids it; spam and fraud risk |
| Grades, GPA, transcript | Omitted | The assignment forbids it; subjects are listed without grades |
| Certificates, olympiad diploma scan, ID documents | Omitted | Documents contain identifiers; the achievement is stated in text only |
| University, major, year of study | Public | Required content |
| School name and graduation year | Public | Required content; widely known private school, no class or teacher details |
| Hobbies, achievements | Public | Required content |
| Email address (bbdavi@icloud.com) | Public | Chosen by me as the contact channel; it reveals no other personal data |
| GitHub profile | Public | Professional link; the linked repository is checked for secrets before publishing |
| Hosting, GitHub and email passwords | Private | Never written to the repository or the submission |

## 3. Privacy and ethical risk assessment

| Risk | Where it can happen | Mitigation |
|------|---------------------|-----------|
| Oversharing | The photo, the contact page, the linked GitHub repository | Classification table above; the Finance Tracker repository is checked for `.env` files, passwords and keys before it is linked; phone and address are never written anywhere in the project |
| Copyright | Photos, icons, fonts, code taken from the internet | Only my own photo; a text monogram instead of icons; system fonts; no copied code. Any reused component would be listed with its license in README.md |
| False claims | AI-generated text may exaggerate ("professional boxer", "expert in Docker") | Every sentence is checked against the facts I gave; skills are listed without levels; "boxing" is described as childhood training, not a professional career |
| Bias in generated text | AI can make texts stereotyped or overly promotional, or translate Kazakh poorly | I review every text in all three languages; translations are adjusted manually; the tone is neutral and factual |
| Account security | Hosting, GitHub and email accounts | Strong unique passwords and two-factor authentication on GitHub and email; no credentials in the repository or the submission; the site has no login, so there are no user accounts to protect |
| Spam to the published email | The email on the Contact page | Mail-app spam filter; iCloud allows creating a separate alias if spam grows; the address can be changed in one place (`content/*.json`) |

## 4. Contact method

Visitors contact me through:

1. A link to my GitHub profile.
2. An email link.
3. A contact form. It checks the name and message in the browser and then opens the visitor's own email app with a pre-filled letter. The form sends nothing to the server and stores nothing.

No phone number, messenger account or address is published.
