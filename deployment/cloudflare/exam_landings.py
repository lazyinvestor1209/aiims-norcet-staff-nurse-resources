"""Create crawlable, exam-specific pages only for actually published SSC mocks."""
import json
import re
import runpy
from html import escape
from pathlib import Path
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

ORIGIN = "https://www.justmockai.com"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"

# Editorial guidance is intentionally specific to each exam's practice needs.
# Exact test formats and marking come from the released catalog, not assumptions.
GUIDES = {
    "cgl": ("SSC CGL", "Build accuracy across arithmetic, reasoning, general awareness and English before increasing speed. In quantitative aptitude, alternate calculation practice with formula recall; keep track of avoidable arithmetic mistakes.",
            "Revise the weakest section after a mock rather than immediately attempting another full paper. Compare accuracy and unanswered questions by subject, and return to difficult chapter topics before trying a new timed paper."),
    "chsl": ("SSC CHSL", "Practise short calculations, reading comprehension and reasoning in focused study blocks. Build familiarity with grammar rules and common vocabulary, and practise general awareness in small daily sessions.",
             "When reviewing your mock, distinguish a question you did not understand from a question you could solve but ran out of time for. Use flexible practice first for weak topics, then switch to strict simulation to work on pacing."),
    "mts": ("SSC MTS", "Start with essential numerical skills, everyday reasoning, basic English and general awareness. Take a different approach to revision for questions that need calculation and questions that rely on factual recall.",
            "Read the marking rules for each session before beginning. A wrong answer may have a different consequence depending on the section or profile, so assess guessing and accuracy against the exact instructions of the selected test."),
    "cpo": ("SSC CPO", "Use timed practice to develop reliable reasoning and calculation skills. Pair general awareness revision with practice in English, and review topics that repeatedly lead to confusion instead of only repeating your strongest sections.",
            "This resource covers published written-exam practice only. Check the official recruitment notice for eligibility, physical or medical requirements and other selection stages; the online practice scores do not assess those requirements."),
    "gd": ("SSC GD", "Build confidence in foundational numerical reasoning, general awareness and language skills with short focused practice sets. Review the relevant syllabus and language requirements before selecting a paper.",
           "Practise written-exam pacing and review mistakes after submission. The published practice papers do not assess physical or medical eligibility, which must be checked against the current official recruitment notice."),
}


def add_exam_landings(site, renderer_path):
    site = Path(site)
    catalog = json.loads((site / "ssc-catalog.json").read_text(encoding="utf-8"))
    mocks = catalog["mocks"]
    profiles = {}
    for mock in mocks:
        family = mock["profileId"].split("-", 1)[0]
        if family not in GUIDES:
            raise ValueError("Review new SSC exam family before indexing: " + family)
        for key in ("id", "seriesId", "profileId"):
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", mock[key]):
                raise ValueError("Unexpected published mock identifier")
        if mock["seriesId"] != mock["profileId"]:
            raise ValueError("SSC mock profile and series mismatch")
        profiles.setdefault(mock["profileId"], []).append(mock)
    if not profiles:
        raise ValueError("Missing published SSC mock inventory")
    renderer = runpy.run_path(str(renderer_path))["render_page"]
    shell = (site/"exams.html").read_text(encoding="utf-8")
    sitemap = site / "sitemap.xml"
    tree = ET.parse(sitemap)
    root = tree.getroot()
    locs = {node.text for node in root.iter("{" + NS + "}loc")}
    directory = site / "ssc" / "exam-preparation"
    if directory.exists():
        raise ValueError("Refusing to overwrite existing exam preparation pages")
    cards = []
    esc = lambda s: escape(str(s), quote=True)
    for profile, papers in sorted(profiles.items()):
        family = profile.split("-", 1)[0]
        label, intro, review = GUIDES[family]
        series_title = papers[0]["seriesTitle"]
        if not series_title.startswith(label) or any(p["seriesTitle"] != series_title for p in papers):
            raise ValueError("Inconsistent SSC series title: " + profile)
        route = "/ssc/exam-preparation/" + profile + "/"
        canonical = ORIGIN + route
        if canonical in locs:
            raise ValueError("Duplicate exam landing: " + canonical)
        count = sum(paper["questions"] for paper in papers)
        description = (f"Prepare for {series_title} with free mock tests, timed practice, chapter revision, "
                       "answer explanations and a study plan on independent JustMockAI.")
        if len(description) > 160:
            description = f"Prepare for {series_title} with free mock tests, timed practice, answer explanations and chapter revision on independent JustMockAI."
        if not 130 <= len(description) <= 160:
            raise ValueError("Review exam description length: " + label)
        rows = []
        for paper in papers:
            query = urlencode({"exam": "ssc", "mocks": 1, "series": paper["seriesId"], "mock": paper["id"]})
            href = "../../../exams.html?" + query
            rows.append(f'<li class="public-study-card"><a href="{esc(href)}"><strong>{esc(paper["title"])}</strong>'
                        f'<span>{paper["questions"]} questions · {paper["minutes"]} minutes</span></a></li>')
        body = (f'<nav aria-label="Breadcrumb"><a href="../../">SSC preparation</a> / {esc(label)}</nav>'
                f'<p>{esc(intro)}</p><p>Practise using {len(papers)} published original full mock tests '
                f'containing {count:,} question slots. Each paper links to its published interactive test and '
                'displays the exact timing and marking instructions before you start. No account is required.</p>'
                f'<div data-ssc-fallback><h2>Available {esc(series_title)} mock tests</h2><ul class="public-study-grid">{"".join(rows)}</ul></div>'
                f'<h2>How to prepare and review</h2><p>{esc(review)}</p>'
                '<p>These independent practice papers are not official previous-year papers. '
                'Check the applicable SSC notice for the latest syllabus and selection rules.</p>'
                '<p><a href="../../">Explore SSC chapter practice</a> · '
                '<a href="../../mock-tests/">Compare all published SSC mock tests</a></p>')
        html = renderer("../../../", route, f"Free {series_title} Mock Tests | JustMockAI",
                        description, f"{series_title} mock tests and preparation", body, shell)
        target = directory / profile / "index.html"
        target.parent.mkdir(parents=True)
        target.write_text(html, encoding="utf-8")
        entry = ET.SubElement(root, "{" + NS + "}url")
        ET.SubElement(entry, "{" + NS + "}loc").text = canonical
        locs.add(canonical)
        cards.append(f'<li class="public-study-card"><a href="../exam-preparation/{profile}/"><strong>{esc(series_title)}</strong>'
                     f'<span>{len(papers)} published mock tests · {count:,} question slots</span></a></li>')
    landing = site / "ssc" / "mock-tests" / "index.html"
    original = landing.read_text(encoding="utf-8")
    marker = '<h2>Available full mock tests</h2>'
    if original.count(marker) != 1:
        raise ValueError("Review changed SSC mock landing before adding exam-specific navigation")
    landing.write_text(original.replace(marker, '<h2>Choose your SSC exam</h2><ul class="public-study-grid">'
                                        + "".join(cards) + '</ul>' + marker, 1), encoding="utf-8")
    ET.register_namespace("", NS)
    ET.indent(tree, space="  ")
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    # Only the Cloudflare artifact contains these additional series documents.
    # Advertise exact available IDs so normal UI cards can link to the canonical
    # route without breaking historical source/GitHub Pages deployments.
    marker = '<meta name="justmockai-public-ssc-series" content="' + ",".join(sorted(profiles)) + '">'
    for path in [site / "exams.html", *(site / "ssc").rglob("index.html")]:
        value = path.read_text(encoding="utf-8")
        if value.count("</head>") != 1 or marker in value:
            raise ValueError("Unexpected shared series shell: " + str(path))
        path.write_text(value.replace("</head>", marker + "</head>", 1), encoding="utf-8")
    print(f"SSC EXAM LANDINGS: {len(profiles)} distinct published exam pages; sitemap now has {len(locs)} URLs.")
