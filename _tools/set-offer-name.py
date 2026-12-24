#!/usr/bin/env python3
"""One name for the free offer on every ad page (Zenas 12/24 10:43am PT: "Lead Leak" is a registered
trademark of a law-firm marketing company; replacement names cleared in his screen).

The ONE value lives in _tools/offer-name.txt (a single line). This script rewrites every ad page under
go/ and book/ so the offer appears under exactly that name. Until Mike picks (Tasks row 335) the file keeps today's
name; the day he picks, change the one line and run this script. Nothing else on the page changes.

  python3 _tools/set-offer-name.py          # apply the name in offer-name.txt to every go/ page
  python3 _tools/set-offer-name.py --check  # change nothing; exit 1 if any other name still shows

Allowed names (all of them end in "Check"; the page text around them reads right with each):
  Lead Leak Check            today's working name (TRADEMARK RISK: do not go live with it)
  Free Lead Response Check   Zenas's pick -> stored here as "Lead Response Check" (the page already says "free")
  Missed-Lead Check          Zenas's second choice
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWN = ["Lead Leak Check", "Lead Response Check", "Missed-Lead Check"]
RISK = ["Lead Leak Check"]

def read_name():
    v = open(os.path.join(ROOT, "_tools", "offer-name.txt"), encoding="utf8").read().strip()
    if v not in KNOWN:
        sys.exit("offer-name.txt must be one of %s (got %r)" % (KNOWN, v))
    return v

def go_pages():
    for sub in ("go", "book"):   # ad pages + the book QR pages (Ezra's kit, same offer link)
        for d, _, files in os.walk(os.path.join(ROOT, sub)):
            for f in files:
                if f.endswith(".html"):
                    yield os.path.join(d, f)

def main():
    check = "--check" in sys.argv
    want = read_name()
    bad = []
    for p in go_pages():
        s = open(p, encoding="utf8").read()
        new = s
        for k in KNOWN:
            if k != want:
                new = new.replace(k, want)
        # "a free Lead..." must stay "a free" and never double the word
        new = new.replace("free free", "free")
        if new != s:
            bad.append(os.path.relpath(p, ROOT))
            if not check:
                open(p, "w", encoding="utf8").write(new)
    if want in RISK:
        print("NOTE: offer name is still %r, a registered trademark of someone else (Zenas 12/24). "
              "Fine for a draft, a BLOCKER at go-live." % want)
    if check:
        if bad:
            print("MISMATCH: other names found in:", ", ".join(bad)); sys.exit(1)
        print("OK: every go/ page uses %r" % want)
        sys.exit(1 if want in RISK and "--live" in sys.argv else 0)
    print("applied %r; rewrote %d file(s): %s" % (want, len(bad), ", ".join(bad) or "none (already right)"))

if __name__ == "__main__":
    main()
