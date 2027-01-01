#!/usr/bin/env python3
"""Create two substantive Railway public guides and private native practice routes.

All pages use the existing interactive workspace, with static editorial content
available to learners before JavaScript loads. Paper/result/saved routes keep
noindex and never expose learner data or scored question content.
"""
import json
import re
import shutil
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

SITE = Path(__file__).resolve().parent
ROOT = "https://www.justmockai.com"
PROFILE = "rrb-level1-cen09-2025-cbt"
NOTICE = "https://www.rrbcdg.gov.in/uploads/2025/09-LVL1/092025-CEN.pdf#page=28"
NOTICE_LANGUAGES = "https://www.rrbcdg.gov.in/uploads/2025/09-LVL1/092025-CEN.pdf#page=31"
PATTERN = re.compile(r"rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])")
HOME_DESCRIPTION = "Prepare for RRB Group D (Level 1) in 2027 with a free study plan, the prior CEN 09/2025 CBT pattern, subject-wise guidance and original mock practice."
MOCK_DESCRIPTION = "Practise free RRB Group D CBT mock tests with 100 questions in 90 minutes, English and Hindi, one-third negative marking and answer explanations."
PUBLIC_ROUTES = ("/railway/", "/railway/mock-tests/")


def link(href, title, external=False):
    return '<a href="' + escape(href, quote=True) + '"' + (' rel="noopener noreferrer"' if external else '') + '>' + escape(title) + '</a>'


def pattern_summary():
    return (
        '<p>Our independent Railway Group D / Level 1 practice follows the earlier CEN 09/2025 CBT pattern. '
        'This helps with 2027 preparation; it is not a claim about the next recruitment notice or exam date.</p>'
        '<ul><li>100 questions in 90 minutes, with one overall timer.</li>'
        '<li>General Science: 25; Mathematics: 25; General Intelligence and Reasoning: 30; General Awareness and Current Affairs: 20.</li>'
        '<li>One mark for a correct answer, minus one-third mark for a wrong answer, zero for an unanswered question.</li></ul>'
        '<p>The official subject distribution is indicative. The earlier notice provides 120 minutes for eligible candidates using a scribe; '
        'the standard mock timer here is 90 minutes. The CBT practice does not simulate PET, document verification or medical examination.</p>'
        '<p>' + link(NOTICE, "Official CEN 09/2025 CBT pattern · section 14.1", True) + ' · ' +
        link(NOTICE_LANGUAGES, "Official language rules", True) + '</p>'
    )


def home_guide(papers):
    return (
        '<p>Start with the free full-length Railway Group D mock series, then review the topics where you lose marks. '
        'You can practise in English or Hindi without creating an account.</p>'
        '<p data-ssc-fallback>' + link("./railway/mock-tests/", "Open free Railway Group D mock tests") + '</p>'
        '<h2>Railway Group D CBT syllabus and study plan</h2>' + pattern_summary() +
        '<ol><li><strong>General Science:</strong> revise school-level physics, chemistry and life sciences; explain each missed concept in your own words.</li>'
        '<li><strong>Mathematics:</strong> work on arithmetic, percentages, ratio, time and work, and basic mensuration. Practise calculation accuracy before speed.</li>'
        '<li><strong>Reasoning:</strong> alternate number and letter patterns, directions, relations and logical deductions. Check the rule behind each answer.</li>'
        '<li><strong>General Awareness:</strong> revise static Indian history, geography, polity and current affairs with reliable sources.</li></ol>'
        '<p>Try a timed paper, note your incorrect and unanswered questions, and use those notes to plan your next study session. '
        'Check official RRB notices for changes to eligibility, dates, syllabus or selection stages.</p>'
    )


def mock_guide(papers):
    count = len(papers)
    noun = "mock test is" if count == 1 else "mock tests are"
    entries = "".join(
        '<li>' + link("./railway/mock-tests/" + paper["id"] + "/", paper["title"]) + '</li>'
        for paper in papers)
    return (
        '<p>' + str(count) + ' full-length Railway Group D ' + noun + ' published. '
        'Each paper contains 100 original reviewed practice questions with answer explanations; these are not official past papers.</p>'
        '<h2 data-ssc-fallback>Available full mock tests</h2><ul data-ssc-fallback>' + entries + '</ul>'
        '<h2>Exam pattern and scoring</h2>' + pattern_summary() +
        '<h2>How to use the mock test</h2><ol>'
        '<li>Open an available mock and select English or Hindi in the test instructions. The app supports these two practice languages; '
        'the official notice permits additional languages that are not implemented here.</li>'
        '<li>Use the strict simulation with the overall timer, or flexible practice for revision. Attempt questions independently before checking answers.</li>'
        '<li>After submitting, review incorrect and unattempted questions and read the explanations. Results are stored in your browser.</li>'
        '<li>Use the earlier marking scheme to interpret your score. For example, 60 correct, 15 wrong and 25 blank give 55 marks out of 100. '
        'This is a personal practice score, not an official rank or exam result.</li></ol>'
        '<p>' + link("./railway/", "Railway Group D preparation guide") + '</p>'
    )


def pages(site):
    manifest = json.loads((site / "railway-manifest.json").read_text(encoding="utf-8"))
    papers = manifest["mocks"]
    if (manifest.get("schema") != 1 or manifest.get("exam") != "railway" or manifest.get("profileId") != PROFILE
            or not papers or not all(isinstance(m.get("id"), str) and PATTERN.fullmatch(m["id"])
                and m.get("profileId") == PROFILE and m.get("questions") == 100 and m.get("minutes") == 90
                and m.get("languages") == ["en", "hi"] for m in papers)
            or len({m["id"] for m in papers}) != len(papers)
            or manifest.get("questionCount") != 100 * len(papers)):
        raise ValueError("Invalid reviewed Railway native route inventory")
    sitemap = [n.text for n in ET.parse(site / "sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    if len(sitemap) != len(set(sitemap)) or {u for u in sitemap if u.startswith(ROOT + "/railway/")} != {ROOT + p for p in PUBLIC_ROUTES}:
        raise ValueError("Railway sitemap differs from exact public guides")
    shell = (site / "exams.html").read_text(encoding="utf-8")
    destination = site / "railway"
    if destination.exists():
        if destination.is_symlink() or not destination.is_dir():
            raise ValueError("Unsafe Railway generated directory")
        shutil.rmtree(destination)
    entries = [
        ("railway/index.html", "RRB Group D 2027 Preparation | JustMockAI", HOME_DESCRIPTION, "RRB Group D preparation", "/railway/", None, False, True),
        ("railway/mock-tests/index.html", "Free RRB Group D Mock Tests 2027 | JustMockAI", MOCK_DESCRIPTION, "Free RRB Group D mock tests", "/railway/mock-tests/", None, False, True),
        ("railway/mock-tests/saved/index.html", "Saved Railway practice | JustMockAI", MOCK_DESCRIPTION, "Saved Railway practice", "/railway/mock-tests/", None, True, False),
    ]
    for m in papers:
        prefix = "railway/mock-tests/" + m["id"] + "/"
        entries.extend([
            (prefix + "index.html", m["title"] + " | JustMockAI", MOCK_DESCRIPTION, m["title"], "/railway/mock-tests/", m["id"], False, False),
            (prefix + "result/index.html", "Saved Railway mock result | JustMockAI", MOCK_DESCRIPTION, "Saved Railway mock result", "/railway/mock-tests/", m["id"], True, False),
        ])
    for path, title, description, heading, canonical, paper, result, public in entries:
        dest = site / path
        tags = '<base href="' + "../" * (len(Path(path).parts) - 1) + '"><link rel="canonical" href="' + ROOT + canonical + '">'
        if not public:
            tags += '<meta name="robots" content="noindex, follow">'
        if paper:
            tags += '<meta name="railway-native-paper" content="' + paper + '">'
        page = shell.replace("<head>", "<head>" + tags, 1)
        page = re.sub(r"<title>.*?</title>", lambda _: "<title>" + escape(title) + "</title>", page, count=1)
        page = re.sub(r'<meta name="description" content="[^"]*">', lambda _: '<meta name="description" content="' + escape(description, quote=True) + '">', page, count=1)
        page = page.replace('href="#exam-main"', 'href="./' + path.removesuffix("index.html") + '#exam-main"', 1)
        if public:
            page = page.replace("</head>", '<link rel="stylesheet" href="./public-study.css?v=3-compact-native-ssc-guide"></head>', 1)
            page = page.replace('class="exam-workspace-page"', 'class="exam-workspace-page public-study-page ssc-native-page"', 1)
            page = page.replace('id="exam-brand-home" href="./exams.html?exam=all"', 'id="exam-brand-home" href="./railway/"', 1)
            page = page.replace('id="exam-brand-context">EXAMS', 'id="exam-brand-context">RAILWAY', 1)
            static_nav = ''.join(link(href, label) for href, label in (
                ("./railway/", "Home"), ("./railway/mock-tests/", "Mock series"), ("./exams.html?exam=all", "All exams")))
            page = page.replace('id="exam-navigation" aria-label="Main navigation"></nav>', 'id="exam-navigation" aria-label="Main navigation">' + static_nav + '</nav>', 1)
            body = '<article id="railway-native-guide" class="policy-article ssc-native-guide"><h1>' + escape(heading) + '</h1>'
            body += home_guide(papers) if canonical == "/railway/" else mock_guide(papers)
            body += '<p>JustMockAI is an independent educational resource, not a Railway Recruitment Board or an official examination service. ' + link("./editorial.html", "Editorial policy") + ' · ' + link("./contact.html", "Report a correction") + ' · ' + link("https://www.rrbcdg.gov.in/", "Official RRB notices", True) + '</p></article>'
        else:
            body = "<h1>" + escape(heading) + "</h1>"
            body += "<p>This saved result is stored in your own browser. Open your saved test history to see local results.</p>" if result else "<p>Open the interactive practice reader to use this original reviewed test. No questions or saved attempt data are displayed here before the reader loads.</p>"
            body += '<p>' + link("./railway/mock-tests/", "Railway mock series") + ' · ' + link("./railway/", "Railway preparation") + '</p>'
        page, count = re.subn(r'<main id="exam-main">.*?</main>', lambda _: '<main id="exam-main">' + body + '</main>', page, count=1, flags=re.S)
        if count != 1:
            raise ValueError("Missing Railway shared main")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    pages(SITE)
