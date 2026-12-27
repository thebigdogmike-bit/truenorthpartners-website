#!/usr/bin/env python3
"""Go-live gate for the trades-first site. Read-only: it changes nothing.

  python3 _tools/release-gate.py

Exit 0 = nothing blocks the merge. Exit 1 = at least one BLOCKER (listed with file and what to do).
The PR stays DRAFT, and nobody taps Merge, while this prints any BLOCKER.

Mechanical checks (links, schema, booking URL, banned words) are mine to fix.
CONTENT checks (draft banner, yellow "OK?" notes, reviewer notes) are decisions for David / Mike / Zenas:
the script lists them, it never deletes someone's pending question.
"""
import html, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = ["index.html", "how-it-works/index.html", "who-we-help/index.html", "why-leads-dont-become-jobs/index.html"]
LEGAL = ["terms.html", "privacy.html", "terms-of-use.html", "404.html"]
SITE = "https://truenorthpartners.ai"
CANON = {"index.html": SITE + "/", "how-it-works/index.html": SITE + "/how-it-works/", "who-we-help/index.html": SITE + "/who-we-help/", "why-leads-dont-become-jobs/index.html": SITE + "/why-leads-dont-become-jobs/"}
blockers, passes = [], []


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf8").read()


def block(msg):
    blockers.append(msg)


def ok(msg):
    passes.append(msg)


def visible(s):
    b = s[s.find("<body"):]
    b = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", "", b, flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b)))


# 1) indexing + draft furniture (content decisions)
for p in PUBLIC:
    s = read(p)
    if re.search(r'<meta name="robots" content="[^"]*noindex', s):
        block("%s: still noindex (flip only at go-live, after every item below is clear)" % p)
    if 'class="draftbar"' in s:
        block("%s: visible DRAFT banner ('Not live') is still on the page" % p)
    n = len(re.findall(r'class="ok"', s))
    if n:
        block("%s: %d yellow 'OK?' note(s) wait on David/Mike/Zenas (each needs a yes, then the note is deleted)" % (p, n))
    c = re.findall(r"<!--.*?-->", s, flags=re.S)
    if c:
        block("%s: %d developer comment(s) in the page source (draft notes and pricing words must not ship)" % (p, len(c)))
    v = visible(s)
    for kw in ["Final FAQ from", "Not live", "Nehemiah", "David’s", "held until", "DRAFT"]:
        if kw in v:
            block("%s: visible reviewer/dev text contains %r" % (p, kw))
for p in LEGAL:
    s = read(p)
    if p != "404.html" and re.search(r'name="robots" content="[^"]*noindex', s):
        block("%s: noindex on a public legal page" % p)
    if re.search(r"<!--.*?(DRAFT|OK\?|Nehemiah).*?-->", s, re.S):
        block("%s: draft comment in source" % p)

# 2) real share image
for p in PUBLIC:
    if "share-image_draft" in read(p):
        block("%s: og:image is still the DRAFT share image (Bezalel's final share image is pending)" % p)
        break

# 3) banned words, whole site
BAN = [r"paid only", r"no growth, no fee", r"orthodon", r"plastic surg", r"fertility", r"calendly", r"merchant-meeting", r"/v2/", r"yours alone", r"belong to you alone", r"never shared", r"send them to a competitor", r"one company per area", r"talking only to you", r"never pass them to anyone", r"other\s*80\s*%\s*stays", r"\bste\.? ?1037", r"suite 1037", r"flat monthly fee"]
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in (".git", "_tools", "media", "fonts", "images")]
    for f in files:
        if not f.endswith((".html", ".txt", ".js", ".css", ".xml")):
            continue
        p = os.path.relpath(os.path.join(d, f), ROOT)
        t = read(p)
        if f.endswith(".html"):
            # also test the visible text: a phrase split by <strong>, &nbsp; or a line break slipped past the raw check (12/24, "The other <strong>80%</strong> stays")
            import html as _h
            t = t + " " + re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", t, flags=re.S))).replace("\u00a0", " "))
        for pat in BAN:
            m = re.search(pat, t, re.I)
            if m:
                block("%s: banned/old text %r (...%s...)" % (p, pat, re.sub(r"\s+", " ", t[max(0, m.start() - 30):m.end() + 30])))

# 4) the helper scripts
for script, name in (("set-book-url.py", "booking URL"), ("sync-home-schema.py", "home schema")):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "_tools", script), "--check"], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    (ok if r.returncode == 0 else block)("%s: %s" % (name, out[-1] if out else "no output"))

# 4b) go-live: the one booking address must be a real https link (not the interim #contact), and no
#     data-book anchor anywhere may still point at a placeholder/fragment (an ad must never land on #contact)
_bu = open(os.path.join(ROOT, "_tools", "book-url.txt"), encoding="utf-8").read().strip()
if not _bu.startswith("https://"):
    block("booking URL is still the interim value %r (_tools/book-url.txt): swap in the GHL calendar link and run set-book-url.py before go-live" % _bu)
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in (".git", "_tools", "media", "fonts", "images")]
    for f in files:
        if f.endswith(".html"):
            p = os.path.relpath(os.path.join(d, f), ROOT)
            for m in re.finditer(r'<a\b[^>]*\bdata-book\b[^>]*>', read(p)):
                h = re.search(r'href="([^"]*)"', m.group(0))
                if h and not h.group(1).startswith("https://") and p.startswith(("go/", "book/")):
                    block("%s: ad-page booking link %r is not a real https link" % (p, h.group(1)))

# 5) every local link / asset / fragment resolves
ids = {}


def page_ids(p):
    if p not in ids:
        ids[p] = set(re.findall(r'\bid="([^"]+)"', read(p)))
    return ids[p]


def to_file(u):
    path = u.split("#")[0].split("?")[0]
    if path.endswith("/"):
        path += "index.html"
    return path.lstrip("/")


bad, n = [], 0
for p in PUBLIC + LEGAL:
    s = read(p)
    for m in re.finditer(r'\b(?:href|src)="([^"]+)"', s):
        u = m.group(1)
        if u.startswith(("http", "mailto:", "tel:", "data:")):
            continue
        n += 1
        if u.startswith("#"):
            if u[1:] and u[1:] not in page_ids(p):
                bad.append("%s: #%s not on page" % (p, u[1:]))
            continue
        if not u.startswith("/"):
            if "/" in p or u.startswith(".."):
                bad.append("%s: relative link %s (use root paths on pages in folders)" % (p, u))
                continue
            u = "/" + u  # root-level page: a relative link means the same folder
        f = to_file(u)
        if not os.path.isfile(os.path.join(ROOT, f)):
            bad.append("%s: %s -> missing file" % (p, u))
            continue
        if "#" in u and f.endswith(".html") and u.split("#")[1] not in page_ids(f):
            bad.append("%s: %s -> anchor missing" % (p, u))
(block if bad else ok)("links: %d local links checked%s" % (n, ("; " + "; ".join(bad[:6])) if bad else ", all resolve"))
sm = re.findall(r"<loc>https://truenorthpartners.ai([^<]*)</loc>", read("sitemap.xml"))
miss = [u for u in sm if not os.path.isfile(os.path.join(ROOT, to_file(u)))]
(block if miss else ok)("sitemap: %d URLs%s" % (len(sm), (" missing: %s" % miss) if miss else ", all exist"))
(block if any(w not in sm for w in ["/", "/who-we-help/", "/how-it-works/"]) else ok)("sitemap lists the 3 main pages")

# 6) canonical = own URL, one per page; mailing-address label in every footer
for p in PUBLIC:
    cs = re.findall(r'<link rel="canonical" href="([^"]+)"', read(p))
    (ok if cs == [CANON[p]] else block)("%s: canonical %s" % (p, cs))
for p in PUBLIC + LEGAL:
    s = read(p)
    if "Poway Rd" in s and "Mailing address" not in s:
        block("%s: Poway address not labelled Mailing address (Zenas condition)" % p)

# 7) image/video diet: no big file may ship unless something loads it (old medical-niche stock video must not ride along)
refs_text = ""
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in (".git", "media", "fonts")]
    for f in files:
        if f.endswith((".html", ".txt", ".js", ".css", ".xml", ".json", ".webmanifest")):
            refs_text += read(os.path.relpath(os.path.join(d, f), ROOT)) + "\n"
orphans, total = [], 0
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in (".git", "_tools")]
    for f in files:
        full = os.path.join(d, f)
        rel = os.path.relpath(full, ROOT)
        sz = os.path.getsize(full)
        total += sz
        if rel.split(os.sep)[0] in ("media", "images") and sz > 200 * 1024 and rel not in refs_text and "/" + rel not in refs_text:
            orphans.append("%s (%d KB)" % (rel, sz // 1024))
(block if orphans else ok)("image/video diet: %s" % (("%d file(s) over 200 KB that no page loads: %s" % (len(orphans), "; ".join(orphans[:8]))) if orphans else "every big media file is loaded by a page"))
(block if total > 8 * 1024 * 1024 else ok)("site weight: %.1f MB of files in the repo (limit 8 MB)" % (total / 1048576))

# 8) offer name: "Lead Leak" is someone else's registered trademark (Zenas 12/24 10:43am). No public page may show it at go-live.
lead_leak = []
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in (".git", "_tools", "node_modules")]
    for f in files:
        if f.endswith((".html", ".txt", ".xml", ".json")):
            rel = os.path.relpath(os.path.join(d, f), ROOT)
            if re.search(r"lead[\s-]*leak", read(rel), re.I):
                lead_leak.append(rel)
(block if lead_leak else ok)("offer name: %s" % (("old name 'Lead Leak' still on %s (Mike picks the new one; then run _tools/set-offer-name.py from the ad-page PR)" % ", ".join(lead_leak[:6])) if lead_leak else "no page uses the trademarked 'Lead Leak' name"))

print("PASSED CHECKS:")
for x in passes:
    print("  ok  ", x)
if blockers:
    print("\nBLOCKERS (%d):" % len(blockers))
    for x in blockers:
        print("  BLOCKER", x)
    print("\nNOT READY TO MERGE.")
    sys.exit(1)
print("\nNo blockers. Ready for Abraham's final OK, then Mike's tap.")
