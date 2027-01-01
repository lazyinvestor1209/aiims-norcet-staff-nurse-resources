"""Decorate only sitemap-listed public HTML in the JustMockAI launch artifact.

Single source of truth: existing exact public URL list. Never change private
query routing, preview HTTP protection, study content or learner storage.
"""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ORIGIN = "https://www.justmockai.com"
SHARE = ORIGIN + "/seo-share.png?v=3-justmockai-violet"
FAVICON = ORIGIN + "/favicon.png"
HUBS = {
    "/exams?exam=all": ("exams.html", "Free SSC, NORCET & Railway Mock Tests | JustMockAI",
        "Free SSC, NORCET, Staff Nurse and Railway Group D preparation. Explore exam-pattern mock tests, detailed answer explanations and independent study tools."),
    "/?exam=nursing": ("index.html", "Free NORCET & Staff Nurse Mock Tests | JustMockAI",
        "Free AIIMS NORCET and Staff Nurse mock tests, nursing MCQs, chapter-wise revision, previous-year practice and answer explanations on JustMockAI."),
}
DESCRIPTIONS = {
    "/disclaimer": "Read JustMockAI's independent exam preparation disclaimer, limitations of practice material, official exam verification guidance and correction process.",
    "/about": "Learn about JustMockAI, an independent study platform offering free SSC, NORCET, Staff Nurse and Railway Group D mock tests and revision tools.",
    "/editorial": "Read how JustMockAI labels original and previous-year practice, checks educational sources, handles clinical information and welcomes corrections.",
    "/privacy": "Understand how JustMockAI stores study progress on your device, handles contact requests, uses hosting services and describes your privacy choices.",
    "/terms": "Read JustMockAI's terms for free educational practice, responsible use of study resources, independent exam preparation and browser-stored progress.",
    "/contact": "Contact JustMockAI for study resource feedback, question corrections or technical problems. Find the project's official support and community links.",
    "/norcet/mock-tests/": "Prepare for NORCET Mains with free full mock tests, 160 questions in 180 minutes, locked sections, answer explanations and saved results. No sign-up.",
}


class Head(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.in_title = False
        self.h1 = ""
        self.in_h1 = False
        self.canonicals = []
        self.meta = {}
        self.schema = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "h1" and not self.h1:
            self.in_h1 = True
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonicals.append(a.get("href"))
        elif tag == "meta":
            self.meta[a.get("name", a.get("property", ""))] = a.get("content")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "h1":
            self.in_h1 = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_h1:
            self.h1 += data


def chapter_description(name):
    candidates = [
        f"Browse {name} resources for NORCET and Staff Nurse exams, with chapter-wise study guidance and links to available practice questions and revision.",
        f"Revise {name} for NORCET and Staff Nurse exams. Browse chapter study guidance, relevant revision resources and available practice.",
        f"Study {name} for NORCET and Staff Nurse exams. Find chapter revision guidance and available practice resources.",
    ]
    return next((s for s in candidates if 130 <= len(s) <= 160),
                min(candidates, key=lambda s: abs(len(s) - 145)))


def route_file(site, url):
    u = urlsplit(url)
    if u.scheme != "https" or u.netloc != urlsplit(ORIGIN).netloc or u.fragment:
        raise ValueError("Unexpected sitemap origin or fragment: " + url)
    key = u.path + ("?" + u.query if u.query else "")
    if key in HUBS:
        return key, site / HUBS[key][0]
    if u.query:
        raise ValueError("Unexpected sitemap query route: " + url)
    return key, site / (u.path.lstrip("/") + ("index.html" if u.path.endswith("/") else ".html"))


def schema_for(key, title, url, description, heading):
    org = {"@type": "Organization", "@id": ORIGIN + "/#organization",
           "name": "JustMockAI", "url": ORIGIN + "/", "logo": FAVICON}
    website = {"@type": "WebSite", "@id": ORIGIN + "/#website",
               "name": "JustMockAI", "alternateName": "Just Mock AI", "url": ORIGIN + "/",
               "publisher": {"@id": org["@id"]}}
    page = {"@type": "CollectionPage" if key in HUBS or key.startswith(("/nursing/", "/norcet/", "/ssc/", "/railway/")) else "WebPage",
            "@id": url + "#webpage", "url": url, "name": title,
            "description": description, "inLanguage": "en",
            "isPartOf": {"@id": website["@id"]}, "publisher": {"@id": org["@id"]}}
    graph = [org, website, page]
    if key.startswith("/nursing/") and key != "/nursing/":
        breadcrumb = {"@type": "BreadcrumbList", "@id": url + "#breadcrumb",
                      "itemListElement": [
                          {"@type": "ListItem", "position": 1, "name": "Nursing", "item": ORIGIN + "/?exam=nursing"},
                          {"@type": "ListItem", "position": 2, "name": "Chapter library", "item": ORIGIN + "/nursing/"},
                          {"@type": "ListItem", "position": 3, "name": heading, "item": url},
                      ]}
        page["breadcrumb"] = {"@id": breadcrumb["@id"]}
        graph.append(breadcrumb)
    if key == "/norcet/mock-tests/":
        breadcrumb = {"@type": "BreadcrumbList", "@id": url + "#breadcrumb",
                      "itemListElement": [
                          {"@type": "ListItem", "position": 1, "name": "Nursing preparation", "item": ORIGIN + "/?exam=nursing"},
                          {"@type": "ListItem", "position": 2, "name": "Free NORCET mock tests", "item": url},
                      ]}
        page["breadcrumb"] = {"@id": breadcrumb["@id"]}
        graph.append(breadcrumb)
    if key.startswith("/ssc/chapters/") or key == "/ssc/mock-tests/":
        breadcrumb = {"@type": "BreadcrumbList", "@id": url + "#breadcrumb",
                      "itemListElement": [
                          {"@type": "ListItem", "position": 1, "name": "SSC preparation", "item": ORIGIN + "/ssc/"},
                          {"@type": "ListItem", "position": 2, "name": heading, "item": url},
                      ]}
        page["breadcrumb"] = {"@id": breadcrumb["@id"]}
        graph.append(breadcrumb)
    if key == "/railway/mock-tests/":
        breadcrumb = {"@type": "BreadcrumbList", "@id": url + "#breadcrumb",
                      "itemListElement": [
                          {"@type": "ListItem", "position": 1, "name": "Railway preparation", "item": ORIGIN + "/railway/"},
                          {"@type": "ListItem", "position": 2, "name": heading, "item": url},
                      ]}
        page["breadcrumb"] = {"@id": breadcrumb["@id"]}
        graph.append(breadcrumb)
    return {"@context": "https://schema.org", "@graph": graph}


def add_seo_metadata(site):
    site = Path(site)
    if not (site / "seo-share.png").is_file():
        raise ValueError("Missing public social image")
    urls = [p.text for p in ET.parse(site / "sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    if not urls or len(urls) != len(set(urls)):
        raise ValueError("Empty or duplicate sitemap")
    seen_titles, seen_descriptions = set(), set()
    for url in urls:
        key, path = route_file(site, url)
        original = path.read_text(encoding="utf-8")
        # Delimit our generated head additions so repeated packaging is safe.
        original = re.sub(r"<!-- sarkaripe-seo:start -->.*?<!-- sarkaripe-seo:end -->\n?", "", original, flags=re.S)
        head = Head()
        head.feed(original)
        title = HUBS[key][1] if key in HUBS else head.title
        description = (HUBS[key][2] if key in HUBS else
                       head.meta.get("description") if key == "/nursing/" else
                       chapter_description(head.h1) if key.startswith("/nursing/") else
                       head.meta.get("description") if key.startswith(("/ssc/", "/railway/")) or key=="/norcet/mock-tests/" else DESCRIPTIONS[key])
        if not title or not isinstance(description, str) or not 130 <= len(description) <= 160 or title in seen_titles or description in seen_descriptions:
            raise ValueError("Missing or duplicate public metadata: " + url)
        seen_titles.add(title)
        seen_descriptions.add(description)
        if head.meta.get("robots") and "noindex" in head.meta["robots"].lower():
            raise ValueError("Noindex on public sitemap URL: " + url)
        if head.canonicals not in ([], [url]):
            raise ValueError("Canonical mismatch: " + url)
        # Query-based hubs share a response with legacy chapter and personal
        # routes. Their synchronous registry injects the exact canonical;
        # a hard-coded one here would conflict on those other routes.
        if key in HUBS and head.canonicals:
            raise ValueError("Shared shell needs a route-specific canonical")
        if key not in HUBS and head.canonicals != [url]:
            raise ValueError("Native landing needs a static canonical")
        # Keep the existing SVG source for UI branding. All public HTML uses
        # the same raster favicon even when its relative path differs.
        original = re.sub(r'<link\b(?=[^>]*\brel=["\'](?:shortcut )?icon["\'])[^>]*>', "", original, flags=re.I)
        tags = [f'<link rel="icon" type="image/png" sizes="64x64" href="{FAVICON}">']
        if key in HUBS:
            original = re.sub(r"<title>.*?</title>", lambda _: "<title>" + escape(title) + "</title>", original, count=1, flags=re.S)
        original, count = re.subn(r'<meta name="description" content="[^"]*">', lambda _: f'<meta name="description" content="{escape(description, quote=True)}">', original, count=1)
        if count != 1:
            raise ValueError("Missing expected description: " + url)
        for attr, fields in (("property", {"og:type":"website", "og:site_name":"JustMockAI", "og:title":title, "og:description":description, "og:url":url, "og:image":SHARE, "og:image:width":"1200", "og:image:height":"630", "og:image:alt":"JustMockAI free exam preparation"}),
                             ("name", {"twitter:card":"summary_large_image", "twitter:title":title, "twitter:description":description, "twitter:image":SHARE, "twitter:image:alt":"JustMockAI free exam preparation"})):
            for name, value in fields.items():
                if name in head.meta:
                    raise ValueError("Unexpected existing social metadata: " + name)
                tags.append(f'<meta {attr}="{name}" content="{escape(value, quote=True)}">')
        data = json.dumps(schema_for(key, title, url, description, head.h1), ensure_ascii=True).replace("<", "\\u003c")
        tags.append('<script type="application/ld+json">' + data + '</script>')
        block = "<!-- sarkaripe-seo:start -->\n" + "\n".join(tags) + "\n<!-- sarkaripe-seo:end -->\n"
        if original.count("</head>") != 1:
            raise ValueError("Invalid head in " + str(path))
        # Insert metadata before the synchronous resolver; it creates one exact
        # canonical and removes hub schema on non-public shared-shell routes.
        if key in HUBS:
            marker = '<script src="./exam-registry.js'
            if original.count(marker) != 1:
                raise ValueError("Expected synchronous exam route resolver")
            original = original.replace(marker, block + marker, 1)
        else:
            original = original.replace("</head>", block + "</head>", 1)
        path.write_text(original, encoding="utf-8")
    print(f"SEO metadata verified for {len(urls)} distinct public canonical pages.")
