#!/usr/bin/env python3
"""Keep the home page's structured data (JSON-LD) identical to what a visitor can read.

  python3 _tools/sync-home-schema.py          # rewrite the block in index.html
  python3 _tools/sync-home-schema.py --check  # exit 1 if the block is out of date

Rule (skill structured-data): schema only for what is visible on the page. The FAQ questions and
answers are copied from the visible #faq section, word for word, so they cannot drift. The
organization facts are the same ones in the footer: name, mailing address, phone, email.
Nothing medical: the five services are the five sections of /who-we-help/.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://truenorthpartners.ai"
P = os.path.join(ROOT, "index.html")
MARK = '<script type="application/ld+json" id="ld-home">'

def visible_text(fragment):
    t = re.sub(r"<[^>]+>", " ", fragment)
    t = html.unescape(re.sub(r"\s+", " ", t)).strip()
    return re.sub(r"\s+([,.;:?!])", r"\1", t)

def faq(s):
    i = s.index('id="faq"'); a = s.rfind("<section", 0, i); b = s.index("</section>", i)
    qs = re.findall(r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>", s[a:b], flags=re.S)
    return [{"@type": "Question", "name": visible_text(q),
             "acceptedAnswer": {"@type": "Answer", "text": visible_text(an)}} for q, an in qs]

def services():
    # the five h2 headings of /who-we-help/, word for word (Abraham 12/29 2:41PM, option B: schema matches the visible page, no new wording)
    return ["Home remodeling", "Roofing", "ADU builders", "Landscape design-build", "Pool builders"]

def graph(s):
    title = re.search(r"<title>(.*?)</title>", s)[1]
    desc = re.search(r'<meta name="description" content="([^"]*)">', s)[1]
    org = {
        "@type": "ProfessionalService", "@id": SITE + "/#organization",
        "name": "True North Partners AI", "legalName": "True North Partners AI L.L.C.",
        "slogan": "Customers, Not Leads.", "description": html.unescape(desc), "url": SITE + "/",
        "logo": SITE + "/images/logo-mark-512.png", "image": SITE + "/images/logo-mark-512.png",
        "telephone": "+1-858-299-7551", "email": "hello@truenorthpartners.ai",
        # Our three own pages, canonical URLs confirmed by Philip 12/24 (Instagram left out until it exists).
        "sameAs": ["https://www.linkedin.com/company/true-north-partners-ai",
                   "https://www.facebook.com/truenorthpartnersai",
                   "https://www.youtube.com/channel/UCeWuupchymOjIExn1siajPw"],
        "address": {"@type": "PostalAddress", "streetAddress": "13446 Poway Rd #1037", "addressLocality": "Poway",
                    "addressRegion": "CA", "postalCode": "92064", "addressCountry": "US"},
        "areaServed": [{"@type": "AdministrativeArea", "name": "San Diego County, CA"}],
        "founder": {"@id": SITE + "/#michael-hatcher"},
        "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "telephone": "+1-858-299-7551",
                         "email": "hello@truenorthpartners.ai", "areaServed": "US-CA", "availableLanguage": "en"},
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Who we help",
                            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n,
                                                                                   "provider": {"@id": SITE + "/#organization"}, "areaServed": "San Diego County, CA"}} for n in services()]},
    }
    person = {"@type": "Person", "@id": SITE + "/#michael-hatcher", "name": "Michael Hatcher", "givenName": "Michael",
              "familyName": "Hatcher", "jobTitle": "Founder", "worksFor": {"@id": SITE + "/#organization"},
              "image": SITE + "/images/michael-hatcher.jpg"}
    site = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "True North Partners AI",
            "inLanguage": "en-US", "publisher": {"@id": SITE + "/#organization"}}
    page = {"@type": "WebPage", "@id": SITE + "/#webpage", "url": SITE + "/", "name": html.unescape(title),
            "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#organization"}, "inLanguage": "en-US"}
    f = {"@type": "FAQPage", "@id": SITE + "/#faq", "mainEntity": faq(s)}
    return {"@context": "https://schema.org", "@graph": [org, person, site, page, f]}

def block(s):
    return MARK + "\n" + json.dumps(graph(s), indent=1, ensure_ascii=False) + "\n</script>"

def main():
    s = open(P, encoding="utf8").read()
    new_block = None
    pat = re.compile(re.escape(MARK) + r".*?</script>", re.S)
    # build from the page WITHOUT the old block, so the result never depends on itself
    base = pat.sub("", s)
    b = block(base)
    if pat.search(s):
        out = pat.sub(lambda m: b, s, count=1)
    else:
        out = s.replace("</head>", b + "\n</head>", 1)
    if "--check" in sys.argv:
        if out != s:
            print("PROBLEM: home JSON-LD is out of date; run _tools/sync-home-schema.py"); sys.exit(1)
        g = graph(base); n = len(g["@graph"][-1]["mainEntity"])
        print("OK: home JSON-LD matches the page (%d FAQ answers copied from the visible FAQ)" % n)
    else:
        open(P, "w", encoding="utf8").write(out)
        print("home JSON-LD written: %d FAQ answers" % len(graph(base)["@graph"][-1]["mainEntity"]))

if __name__ == "__main__":
    main()
