#!/usr/bin/env python3
"""One booking URL for the whole site (decision: Abraham, 2026-12-23 4:25pm PT).

The ONE value lives in _tools/book-url.txt (a single line). This script copies it to every
booking link, so no page hard-codes a booking address.

  python3 _tools/set-book-url.py          # apply the value everywhere (safe to re-run)
  python3 _tools/set-book-url.py --check  # change nothing; exit 1 if anything is off

Two modes, chosen by what book-url.txt holds:
  "#contact"            Interim, until the GHL calendar is live. Every booking button goes to the
                        contact block on the page (or /#contact from pages that have none).
                        Buttons INSIDE the contact block would point at themselves, so they open
                        an email to hello@ instead.
  "https://..."         Launch: the GHL calendar link. Every booking button goes there.

Which links are "booking links": any <a> carrying the attribute data-book (data-book="close" when
the button sits inside the contact block). Nothing else is touched.

Guards (--check): no "calendly" anywhere in the site except the ONE approved link in book-url.txt (and the company name inside privacy.html); every data-book link matches the mode; in
URL mode, no paragraph tagged data-book-legal="interim" may remain (privacy + terms-of-use wording
must be rewritten for the real booking tool, and Zenas must OK it).
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://truenorthpartners.ai"
MAIL = "mailto:hello@truenorthpartners.ai?subject=Introductory%20conversation"

def read_url():
    v = open(os.path.join(ROOT, "_tools", "book-url.txt"), encoding="utf8").read().strip()
    if not (v == "#contact" or re.fullmatch(r"https://[^\s\"'<>]+", v)):
        sys.exit("book-url.txt must be exactly '#contact' or one https:// URL (got %r)" % v)
    return v

def site_files(exts):
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in (".git", "_tools", "node_modules")]
        for f in files:
            if f.endswith(exts):
                yield os.path.join(d, f)

def stray_calendly(text, rel):
    """Mike 12/28 7:01 AM: exactly ONE Calendly link (the value in book-url.txt) is allowed, nothing else.
    The company name may appear only in privacy.html, where the privacy notice must name the booking company."""
    v = open(os.path.join(ROOT, "_tools", "book-url.txt"), encoding="utf8").read().strip()
    rest = text.replace(v, "") if "calendly" in v.lower() else text
    if rel == "privacy.html":
        rest = re.sub(r"separate company, Calendly, the calendar we use for now", "", rest)
    return "calendly" in rest.lower() or "merchant-meeting" in rest.lower()

A_RE = re.compile(r"<a\b[^>]*\bdata-book\b[^>]*>")

def want_href(url, tag, has_contact):
    if url == "#contact":
        if 'data-book="close"' in tag:
            return MAIL
        return "#contact" if has_contact else "/#contact"
    return url

def fix_tag(tag, href):
    if re.search(r'\bhref="[^"]*"', tag):
        return re.sub(r'\bhref="[^"]*"', 'href="%s"' % href, tag, count=1)
    return tag.replace("<a ", '<a href="%s" ' % href, 1)

def main():
    check = "--check" in sys.argv
    url = read_url()
    problems, changed = [], []
    for p in site_files((".html",)):
        s = open(p, encoding="utf8").read()
        has_contact = 'id="contact"' in s
        rel = os.path.relpath(p, ROOT)
        def sub(m):
            tag = m.group(0)
            new = fix_tag(tag, want_href(url, tag, has_contact))
            if new != tag and check:
                problems.append("%s: booking link out of date: %s" % (rel, tag[:110]))
            return new
        out = A_RE.sub(sub, s)
        if url != "#contact" and 'data-book-legal="interim"' in out:
            problems.append("%s: interim legal wording still present while BOOK_URL is a real URL (Zenas must OK new words)" % rel)
        if stray_calendly(out, rel):
            problems.append("%s: Calendly mentioned somewhere other than the one approved booking link" % rel)
        if out != s and not check:
            open(p, "w", encoding="utf8").write(out)
            changed.append(rel)
    # llms.txt: one markdown link
    lp = os.path.join(ROOT, "llms.txt")
    if os.path.exists(lp):
        t = open(lp, encoding="utf8").read()
        if url == "#contact":
            line = "- [Contact True North Partners AI: phone, email, or ask for a 30-minute introductory conversation](%s/#contact)" % SITE
        else:
            line = "- [Book a 30-minute introductory conversation](%s)" % url
        new = re.sub(r"^- \[(?:Book a 30-minute|Contact True North)[^\n]*$", line, t, flags=re.M)
        if new != t:
            if check:
                problems.append("llms.txt: booking line out of date")
            else:
                open(lp, "w", encoding="utf8").write(new); changed.append("llms.txt")
        if stray_calendly(new, "llms.txt"):
            problems.append("llms.txt: Calendly mentioned somewhere other than the one approved booking link")
    n = sum(len(A_RE.findall(open(p, encoding="utf8").read())) for p in site_files((".html",)))
    if check:
        print("BOOK_URL = %s | %d booking links checked" % (url, n))
        if problems:
            print("\n".join("PROBLEM: " + x for x in problems)); sys.exit(1)
        print("OK: all booking links match; no stray Calendly")
    else:
        print("BOOK_URL = %s | %d booking links | files changed: %s" % (url, n, ", ".join(changed) or "none"))
        if problems:
            print("\n".join("PROBLEM: " + x for x in problems)); sys.exit(1)

if __name__ == "__main__":
    main()
