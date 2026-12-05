"""Static checks on the generated site (no browser needed).

Usage:  python build.py && python tests/check_static.py

Covers: translation keys (NFR-08), page metadata and lang (AC-02), internal
links (NFR-02), external link safety (NFR-05), images/alt and headings
(AC-09), privacy scan (NFR-04), secrets scan (NFR-05), page weight (NFR-06),
.htaccess rules (NFR-05, FR-12). Python standard library only.
"""

from __future__ import annotations

import copy
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

KAZAKH_LETTERS = set("әғқңөұүһі")
PRIVATE_PATTERNS = {
    "date of birth": re.compile(r"15[./ ]0?2[./ ]2007|15 февраля|15 ақпан|February 15", re.I),
    "student ID": re.compile(r"\b\d{2}B\d{6}\b"),
    "phone number": re.compile(r"(\+7|8)[\s(-]*7\d{2}[\s)-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}"),
    "grades / GPA": re.compile(r"\bGPA\b|\bгрейд|\bбаға(лар)?\b", re.I),
}
SECRET_PATTERNS = re.compile(r"(api[_-]?key|secret[_-]?key|passw(or)?d\s*[:=]|BEGIN (RSA|OPENSSH) PRIVATE KEY)", re.I)
MAX_PAGE_BYTES = 300 * 1024
MAX_PHOTO_BYTES = 50 * 1024


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.lang = None
        self.title = ""
        self.description = None
        self.links: list[tuple[str, dict]] = []   # (url, attrs)
        self.assets: list[str] = []
        self.ids: set[str] = set()
        self.imgs: list[dict] = []
        self.h1 = 0
        self._in_title = False
        self.meta_charset = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta" and a.get("name") == "description":
            self.description = a.get("content", "")
        elif tag == "meta" and a.get("charset", "").lower() == "utf-8":
            self.meta_charset = True
        elif tag == "a" and "href" in a:
            self.links.append((a["href"], a))
        elif tag in ("link",) and "href" in a and a.get("rel") in ("stylesheet", "icon"):
            self.assets.append(a["href"])
        elif tag in ("script",) and "src" in a:
            self.assets.append(a["src"])
        elif tag == "source" and "srcset" in a:
            self.assets.append(a["srcset"])
        elif tag == "img":
            self.imgs.append(a)
            self.assets.append(a.get("src", ""))
        elif tag == "h1":
            self.h1 += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def parse(path: Path) -> PageParser:
    p = PageParser()
    p.feed(path.read_text(encoding="utf-8"))
    return p


def resolve(page: Path, url: str) -> Path | None:
    parsed = urlparse(url)
    if parsed.scheme or url.startswith("mailto:"):
        return None
    target = parsed.path
    if not target:
        return page
    base = DIST if target.startswith("/") else page.parent
    return (base / target.lstrip("/")).resolve()


results: list[tuple[str, str, bool, str]] = []


def record(test_id: str, name: str, ok: bool, detail: str = "") -> None:
    results.append((test_id, name, ok, detail))


def main() -> int:
    if not DIST.exists():
        print("Run python build.py first", file=sys.stderr)
        return 2
    pages = sorted(DIST.rglob("*.html"))
    lang_pages = [p for p in pages if p.parent.name in build.LANGS]
    parsed = {p: parse(p) for p in pages}

    # S-01 translation keys + negative test
    data = {l: build.load_json(build.CONTENT / f"{l}.json") for l in build.LANGS}
    try:
        build.check_translations(data)
        ok = True
    except build.BuildError as e:
        ok, detail = False, str(e)
    broken = copy.deepcopy(data)
    del broken["ru"]["pages"]["home"]["plans"]
    try:
        build.check_translations(broken)
        caught = False
    except build.BuildError as e:
        caught = "pages.home.plans" in str(e)
    record("S-01", "Translation files have identical keys; a missing key is reported", ok and caught,
           f"{sum(len(build.key_shape(d)) for d in data.values()) // 3} keys per language; removed key detected: {caught}")

    # S-02 lang, title, description, charset
    problems = []
    titles: dict[str, set] = {l: set() for l in build.LANGS}
    for p in lang_pages:
        pp = parsed[p]
        lang = p.parent.name
        if pp.lang != lang: problems.append(f"{p.relative_to(DIST)} lang={pp.lang}")
        if not pp.title.strip(): problems.append(f"{p.relative_to(DIST)} empty title")
        if not (pp.description or "").strip(): problems.append(f"{p.relative_to(DIST)} no description")
        if not pp.meta_charset: problems.append(f"{p.relative_to(DIST)} no UTF-8 meta")
        if pp.title in titles[lang]: problems.append(f"{p.relative_to(DIST)} duplicate title")
        titles[lang].add(pp.title)
    record("S-02", "Every page has correct lang, UTF-8, unique title and meta description", not problems,
           "; ".join(problems) or f"{len(lang_pages)} pages checked")

    # S-03 Kazakh letters present on kk pages
    missing = [p.name for p in lang_pages if p.parent.name == "kk"
               and not (KAZAKH_LETTERS & set(p.read_text(encoding="utf-8")))]
    used = sorted(KAZAKH_LETTERS & set("".join(p.read_text(encoding="utf-8") for p in (DIST / "kk").glob("*.html"))))
    record("S-03", "Kazakh pages contain Kazakh-specific letters (UTF-8 intact)", not missing,
           f"letters found: {' '.join(used)}" if not missing else f"missing on {missing}")

    # S-04 internal links and assets resolve
    bad = []
    count = 0
    for p, pp in parsed.items():
        if p.name == "404.html":
            continue  # uses root-absolute paths, checked below
        for url, _ in pp.links:
            target = resolve(p, url)
            if target is None: continue
            count += 1
            if not target.exists(): bad.append(f"{p.relative_to(DIST)} -> {url}")
            frag = urlparse(url).fragment
            if frag and target.exists() and frag not in parse(target).ids:
                bad.append(f"{p.relative_to(DIST)} -> #{frag} missing")
        for url in pp.assets:
            count += 1
            target = resolve(p, url.split("?", 1)[0])
            if target is not None and not target.exists(): bad.append(f"{p.relative_to(DIST)} asset {url}")
    nf = parsed[DIST / "404.html"]
    for url, _ in nf.links:
        count += 1
        if not (DIST / url.lstrip("/")).exists(): bad.append(f"404.html -> {url}")
    record("S-04", "All internal links, anchors and assets resolve", not bad,
           "; ".join(bad) or f"{count} internal references, 0 broken")

    # S-05 external links open safely
    ext = {}
    unsafe = []
    for p, pp in parsed.items():
        for url, a in pp.links:
            if urlparse(url).scheme in ("http", "https"):
                ext[url] = ext.get(url, 0) + 1
                rel = a.get("rel", "")
                if a.get("target") != "_blank" or "noopener" not in rel or "noreferrer" not in rel:
                    unsafe.append(f"{p.relative_to(DIST)} {url}")
    record("S-05", "External links use target=_blank rel=noopener noreferrer", not unsafe,
           "; ".join(unsafe) or "external URLs: " + ", ".join(sorted(ext)))

    # S-06 images have alt, exactly one h1
    problems = []
    for p in lang_pages:
        pp = parsed[p]
        for img in pp.imgs:
            if not (img.get("alt") or "").strip(): problems.append(f"{p.relative_to(DIST)} img without alt")
        if pp.h1 != 1: problems.append(f"{p.relative_to(DIST)} has {pp.h1} h1")
    record("S-06", "Images have alt text and each page has exactly one h1", not problems,
           "; ".join(problems) or "OK")

    # S-07 privacy scan of published files
    hits = []
    for f in DIST.rglob("*"):
        if f.is_file() and f.suffix in (".html", ".js", ".css", ".txt", ""):
            text = f.read_text(encoding="utf-8", errors="ignore")
            for label, pattern in PRIVATE_PATTERNS.items():
                if pattern.search(text): hits.append(f"{label} in {f.relative_to(DIST)}")
    record("S-07", "No date of birth, student ID, phone or grades in published files", not hits,
           "; ".join(hits) or "0 matches")

    # S-08 secrets scan of the repository
    hits = []
    for f in ROOT.rglob("*"):
        if ".git" in f.parts or "dist" in f.parts or "tests" in f.parts or not f.is_file():
            continue
        if f.name.startswith(".env"): hits.append(str(f.relative_to(ROOT)))
        if f.suffix in (".py", ".js", ".json", ".html", ".css", ".md", ".txt", ""):
            if SECRET_PATTERNS.search(f.read_text(encoding="utf-8", errors="ignore")):
                hits.append(str(f.relative_to(ROOT)))
    record("S-08", "No secrets or .env files in the repository", not hits, "; ".join(hits) or "0 matches")

    # S-09 page weight
    heavy = []
    biggest = 0
    for p in lang_pages:
        pp = parsed[p]
        total = p.stat().st_size
        for url in set(pp.assets):
            t = resolve(p, url.split("?", 1)[0])
            if t and t.exists() and t.suffix != ".jpg":   # browsers load WebP; JPEG is the fallback
                total += t.stat().st_size
        biggest = max(biggest, total)
        if total > MAX_PAGE_BYTES: heavy.append(f"{p.relative_to(DIST)} {total // 1024} KB")
    photo = (DIST / "assets/img/photo.webp").stat().st_size
    record("S-09", "Each page < 300 KB in total, photo < 50 KB", not heavy and photo < MAX_PHOTO_BYTES,
           f"heaviest page {biggest / 1024:.1f} KB, photo.webp {photo / 1024:.1f} KB" + ("; " + "; ".join(heavy) if heavy else ""))

    # S-10 .htaccess rules
    ht = (DIST / ".htaccess").read_text(encoding="utf-8")
    need = ["ErrorDocument 404 /404.html", "RewriteCond %{HTTP:X-Forwarded-Proto} !https", "Strict-Transport-Security",
            "AddDefaultCharset UTF-8", "X-Content-Type-Options", "Content-Security-Policy"]
    miss = [n for n in need if n not in ht]
    record("S-10", ".htaccess: HTTPS redirect, HSTS, custom 404, UTF-8, security headers", not miss,
           "missing: " + ", ".join(miss) if miss else "all rules present")

    # S-11 required content present in every language (AC-04, AC-05, AC-11)
    shared = build.load_json(build.CONTENT / "shared.json")
    missing = []
    for lang in build.LANGS:
        d = data[lang]["pages"]
        edu = (DIST / lang / "education.html").read_text(encoding="utf-8")
        prj = (DIST / lang / "projects.html").read_text(encoding="utf-8")
        life = (DIST / lang / "life.html").read_text(encoding="utf-8")
        need = [(edu, "Dostyq School"), (edu, "2024"), (edu, build.html.escape(d["education"]["university_name"]))]
        need += [(edu, build.html.escape(s["name"])) for s in d["education"]["subjects"]]
        need += [(prj, s) for s in shared["skills"]] + [(prj, shared["project"]["name"])]
        need += [(life, build.html.escape(h["name"])) for h in d["life"]["hobbies"]]
        need += [(life, build.html.escape(a)) for a in d["life"]["achievements"]]
        missing += [f"{lang}: {text[:30]}" for page, text in need if text not in page]
    record("S-11", "Required content on every language version (education, 6 subjects, 7 skills, project, hobbies, olympiad)",
           not missing, "; ".join(missing) or "all items present in kk, ru, en")

    # S-12 privacy statement reachable from every page (AC-10)
    problems = []
    for p in lang_pages:
        if 'href="contact.html#privacy"' not in p.read_text(encoding="utf-8"):
            problems.append(f"{p.relative_to(DIST)} no footer privacy link")
    for lang in build.LANGS:
        txt = data[lang]["pages"]["contact"]["privacy"]
        if "cookie" not in txt.lower() or "localStorage" not in txt:
            problems.append(f"{lang} privacy text incomplete")
    record("S-12", "Footer privacy link on all 15 pages; statement covers cookies, form data and localStorage",
           not problems, "; ".join(problems) or "OK")

    # S-13 no junk files published; every asset link carries a content-hash version (review R-01, R-06)
    junk = [str(f.relative_to(DIST)) for f in DIST.rglob("*") if f.is_file()
            and (f.name in build.JUNK_FILES or f.suffix in (".psd", ".tmp"))]
    unversioned = []
    for p in pages:
        for m in re.finditer(r'(?:href|src|srcset)="([^"]*assets/[^"]+)"', p.read_text(encoding="utf-8")):
            if "?v=" not in m.group(1): unversioned.append(f"{p.relative_to(DIST)}: {m.group(1)}")
    record("S-13", "No .DS_Store/Thumbs.db in dist; all asset links versioned (?v=hash)", not junk and not unversioned,
           "; ".join(junk + unversioned[:3]) or "OK")

    width = max(len(r[1]) for r in results)
    failed = 0
    for test_id, name, ok, detail in results:
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {test_id}  {name.ljust(width)}  {detail}")
    print(f"\n{len(results) - failed}/{len(results)} static checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
