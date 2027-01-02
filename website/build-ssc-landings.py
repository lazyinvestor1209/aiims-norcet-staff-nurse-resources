"""Build clean static SSC study landings from the validated public catalog.

The interactive SSC workspace, attempts, scored question IDs, and public
catalogs are not modified by these editorial projections. Only reviewed
source-reviewed chapter revision notes and authoritative reference links appear
on the static pages. Scored question stems, options and answers stay only in the interactive reader. Counts reflect each exact published catalog build.
"""
import json
import re
import shutil
import subprocess
import tempfile
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urlsplit, urljoin
from xml.etree import ElementTree as ET

ORIGIN = "https://www.justmockai.com"
MARKER = ".generated-ssc-landings"
SUBJECTS = {"quant": "Quantitative Aptitude", "reasoning": "General Intelligence and Reasoning",
            "general-awareness": "General Awareness", "english": "English Comprehension"}
SOURCE_LABELS = {
    "ssc.gov.in": "Staff Selection Commission syllabus notice",
    "sscmpr.gov.in": "SSC regional office syllabus notice",
    "ncert.nic.in": "NCERT textbook", "www.ncert.nic.in": "NCERT textbook",
    "www.legislative.gov.in": "Legislative Department, Constitution of India",
    "cbic-gst.gov.in": "Central Board of Indirect Taxes and Customs",
    "nghm.mnre.gov.in": "Ministry of New and Renewable Energy",
    "dlgdm.gov.bt": "Government of Bhutan, Constitution",
    "www.atollsofmaldives.gov.mv": "Official Maldives atoll information",
    "nic.gov.np": "Government of Nepal, Constitution",
    "moef.gov.in": "Ministry of Environment, Forest and Climate Change",
    "www.pib.gov.in": "Press Information Bureau",
    "yas.gov.in": "Ministry of Youth Affairs and Sports",
    "www.usgs.gov": "US Geological Survey",
    "www.keralasoils.gov.in": "Kerala Soil Museum",
    "rsis.ramsar.org": "Ramsar Sites Information Service",
    "jorhat.assam.gov.in": "Assam district government record",
    "culturalaffairs.assam.gov.in": "Assam Department of Cultural Affairs",
    "whc.unesco.org": "UNESCO World Heritage Centre",
    "ccrtindia.gov.in": "Centre for Cultural Resources and Training",
}
HOME_DESCRIPTION = "Prepare for SSC exams in 2027 with free chapter-wise MCQs, step-by-step answers and full CGL, CHSL, MTS and CPO practice tests on independent JustMockAI."
def mock_description(gd_published):
    if gd_published:
        return "Free SSC CGL, CHSL, MTS, CPO and GD mock tests for 2027 preparation, using reviewed exam patterns, timed sections and detailed answer explanations."
    return "Free SSC CGL, CHSL, MTS and CPO mock tests for 2027 preparation, using reviewed exam patterns. GD mock tests are coming soon; check official notices."


def e(value):
    return escape(str(value), quote=True)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def safe_id(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value))


def public_paths(chapter_ids):
    return ["/ssc/", *("/ssc/chapters/" + cid + "/" for cid in chapter_ids), "/ssc/mock-tests/"]


def workspace(prefix, **params):
    if params == {"mocks": 1}:
        return prefix + "ssc/mock-tests/"
    return prefix + "exams.html?" + urlencode({"exam": "ssc", **params})


def link(href, text):
    return f'<a href="{e(href)}">{e(text)}</a>'


# Map only profiles present in the published catalogue, not unsupported exams.
MOCK_PROFILE_LABELS = {"cgl": "SSC CGL", "chsl": "SSC CHSL", "mts": "SSC MTS", "cpo": "SSC CPO", "gd": "SSC GD"}


def published_mock_families(mocks):
    families = {m["profileId"].split("-", 1)[0] for m in mocks}
    return [label for key, label in MOCK_PROFILE_LABELS.items() if key in families]


def published_mock_overview(mocks):
    labels = published_mock_families(mocks)
    return (f'<p>Published full mock test profiles include {e(", ".join(labels))}. '
            'Choose the relevant exam pattern and check each paper\'s duration and marking before starting.</p>') if labels else ""


def official_link(href, text):
    return f'<a href="{e(href)}" rel="noopener noreferrer">{e(text)}</a>'


def reviewed_mock_profiles():
    """Read the same immutable, validated profile definitions as the exam engine."""
    engine = Path(__file__).resolve().with_name("ssc-catalog.js")
    raw = subprocess.run(
        ["node", "-e", "process.stdout.write(JSON.stringify(require(process.argv[1]).profiles))", str(engine)],
        check=True, capture_output=True, text=True, timeout=15,
    ).stdout
    profiles = json.loads(raw)
    need(isinstance(profiles, list) and all(safe_id(p.get("id")) for p in profiles)
         and len({p["id"] for p in profiles}) == len(profiles), "Invalid reviewed SSC profiles")
    return {p["id"]: p for p in profiles}


def compare_mock_series(series_rows, profiles):
    """Original comparison of actual published series; never duplicate question content."""
    subjects = {**SUBJECTS, "computer": "Computer Knowledge"}
    tips = {
        "cgl-2026-tier1": "Practise moving from reasoning to general awareness, then maths and English. In strict mode, finish each section before its timer closes.",
        "chsl-2026-tier1": "In our published CHSL mock series, English is first; the official notice does not specify the order.",
        "mts-2025-cbe": "Session I is qualifying. Merit practice uses Session II (up to 150 marks); a wrong answer costs one mark in Session II only.",
        "cpo-2026-paper1": "Use the CPO Paper I series rather than CGL or CHSL: the marks per answer differ even though the question and time totals match.",
    }
    rows = []
    for pid, mocks in series_rows.items():
        profile = profiles.get(pid)
        need(profile is not None and mocks and all(m["profileId"] == pid and m["seriesId"] == pid
             and m["seriesTitle"] == mocks[0]["seriesTitle"] and m["questions"] == profile["questions"]
             and m["minutes"] == profile["minutes"] and m["correctMarks"] == profile["mark"]
             and m.get("penalty") == profile.get("penalty") and m.get("timedWindows") == profile.get("timedWindows")
             and m.get("subjectPenalties") == profile.get("subjectPenalties") for m in mocks),
             "SSC comparison is not bound to the published pattern: " + pid)
        year = re.fullmatch(r"[a-z]+-(20[0-9]{2})-[a-z0-9-]+", pid)
        official = urlsplit(profile["notice"])
        need(year and official.scheme == "https" and official.hostname in {"ssc.gov.in", "sscmpr.gov.in"}
             and official.netloc == official.hostname and not official.query and re.fullmatch(r"page=[1-9][0-9]*", official.fragment)
             and official.path.lower().endswith(".pdf"), "Review SSC profile source caption: " + pid)
        pattern_year = year.group(1)
        subject_ids, counts = profile["subjects"], profile["counts"]
        need(len(subject_ids) == len(counts) and all(s in subjects for s in subject_ids)
             and all(type(c) is int and c > 0 for c in counts) and sum(counts) == profile["questions"],
             "Invalid SSC subject counts: " + pid)
        subject_counts = dict(zip(subject_ids, counts))
        if profile.get("timedWindows"):
            penalties = dict(zip(subject_ids, profile["subjectPenalties"]))
            chunks = []
            for window in profile["timedWindows"]:
                ws = window["subjects"]
                need(ws and all(s in subject_counts for s in ws), "Invalid SSC timed window")
                detail = ", ".join(f"{subjects[s]} {subject_counts[s]}" for s in ws)
                values = [penalties[s] for s in ws]
                penalty = (("no negative marking" if values[0] == 0 else f"−{values[0]} wrong")
                           if len(set(values)) == 1 else ", ".join(f"{subjects[s]}: −{penalties[s]} wrong" for s in ws))
                qualifier = " · qualifying subjects" if all(s in profile["qualifying"] for s in ws) else ""
                chunks.append(f'{window["label"]}: {sum(subject_counts[s] for s in ws)} questions / {window["minutes"]} min ({detail}) · {penalty}{qualifier}')
            format_text = "; ".join(chunks)
            mark = f'+{profile["mark"]} correct; wrong-answer marking varies by session'
        else:
            need(len(profile["mins"]) == len(subject_ids) and sum(profile["mins"]) == profile["minutes"],
                 "Invalid SSC sectional timing: " + pid)
            format_text = "; ".join(f"{subjects[s]}: {count} questions / {mins} min"
                                    for s, count, mins in zip(subject_ids, counts, profile["mins"]))
            mark = f'+{profile["mark"]} correct / −{profile["penalty"]} wrong' if profile["penalty"] else f'+{profile["mark"]} correct / no negative marking'
        source_label = f"Official {pattern_year} pattern notice"
        rows.append(
            f'<li class="ssc-comparison-row" data-ssc-series-profile="{e(pid)}">'
            f'<h3>{link("/ssc/mock-tests/"+pid+"/", mocks[0]["seriesTitle"])} '
            f'<span class="ssc-comparison-count">{len(mocks)} published {"mock" if len(mocks)==1 else "mocks"}</span></h3>'
            f'<p class="ssc-comparison-format">{profile["questions"]} questions · {profile["minutes"]} minutes · {e(mark)}</p>'
            f'<p class="ssc-comparison-sections">{e(format_text)}.</p>'
            + (f'<p class="ssc-comparison-tip">{e(tips[pid])}</p>' if pid in tips else "")
            + f'<p class="ssc-comparison-source">{official_link(profile["notice"], source_label)}</p></li>')
    return ('<section class="ssc-series-comparison" aria-labelledby="ssc-series-comparison-title">'
            '<h2 id="ssc-series-comparison-title">Compare published SSC mock test patterns</h2>'
            '<p>Choose the series for your exam. All published papers are free; counts include scheduled papers that may not be open yet. The timings and marks follow the linked reviewed notices, not a guarantee of the official 2027 pattern.</p>'
            '<ul class="ssc-comparison-list">' + "".join(rows) + "</ul></section>")


def common_syllabus_section():
    # Cross-exam advice only: these are independent SSC topics, not a separate
    # RRB, bank, police or state exam inventory.
    return (
        '<h2>Free MCQ practice for common recruitment exam topics</h2>'
        '<p>Preparing for another government recruitment exam? These SSC topic guides can help where your syllabus overlaps. '
        'Start with the relevant topic, check the answer explanation and then retry a similar question.</p>'
        '<ul>'
        f'<li><strong>Railway recruitment (RRB NTPC and Group D):</strong> revise {link("chapters/quant-arithmetic/", "arithmetic")}, '
        f'{link("chapters/reasoning-logical/", "logical reasoning")} and {link("chapters/ga-static/", "general awareness")}. '
        f'Check the official {official_link("https://www.rrbcdg.gov.in/", "Railway Recruitment Board notices")} for your post.</li>'
        f'<li><strong>Banking recruitment (IBPS and SBI):</strong> practise {link("chapters/quant-data-interpretation/", "data interpretation")}, '
        f'{link("chapters/reasoning-logical/", "reasoning")} and {link("chapters/english-comprehension/", "English comprehension")}. '
        f'Check the applicable {official_link("https://www.ibps.in/", "IBPS")} or {official_link("https://sbi.co.in/web/careers", "SBI Careers")} notice.</li>'
        f'<li><strong>SSC GD, police and state recruitment:</strong> select the shared {link("chapters/quant-number-system/", "number system")}, '
        f'{link("chapters/ga-polity/", "Indian polity")} and reasoning topics relevant to your notice. '
        f'Check the {official_link("https://ssc.gov.in/", "SSC portal")} or your state recruitment authority, such as the '
        f'{official_link("https://uppbpb.gov.in/", "UP Police Recruitment and Promotion Board")}.</li>'
        '</ul>'
        '<p>These links open existing SSC chapter practice, not dedicated full mock tests for banking, railway, police or state-specific patterns. '
        'Check the current official notice for your syllabus, including language, regional knowledge, subject weight and selection stages.</p>'
    )


def metadata(name, guide):
    title = f"{name} | SSC Practice MCQs & Revision | JustMockAI"
    description = guide["description"]
    need(isinstance(description, str) and 130 <= len(description) <= 160,
         "Static chapter description needs editorial review: " + name)
    return title, description


def references(question):
    source = question.get("source", {})
    need(source.get("kind") == "original" and isinstance(source.get("reference"), str),
         "Only source-reviewed original questions are eligible")
    # The reference field is editorial evidence; do not display internal evidence
    # prose or repository paths. Preserve only exact approved authoritative URLs.
    urls = list(dict.fromkeys(u.rstrip(".;") for u in re.findall(r"https://[^\s),]+", source["reference"])))
    need(urls, "Practice excerpt has no reviewed reference")
    out = []
    for url in urls:
        parsed = urlsplit(url)
        need(parsed.scheme == "https" and parsed.hostname in SOURCE_LABELS
             and parsed.netloc == parsed.hostname and parsed.username is None,
             "Review a changed or non-primary reference before exposing it")
        label = SOURCE_LABELS[parsed.hostname]
        if parsed.fragment.startswith("page="):
            label += " · page " + parsed.fragment[5:]
        out.append((url, label))
    return out


def reviewed_references(question):
    # Preserve the existing exact original sample admission and source checks,
    # but never duplicate scored question content in the static guide.
    need(question.get("reviewed") is True and question.get("purpose", "practice") == "practice"
         and question.get("mockId") is None, "Unreviewed or nonpractice reference")
    options, rationale, answer = question.get("options"), question.get("optionRationales"), question.get("answer")
    need(isinstance(options, list) and len(options) == 4 and isinstance(rationale, list) and len(rationale) == 4
         and type(answer) is int and 0 <= answer <= 3 and all(isinstance(x, str) and x.strip() for x in options+rationale),
         "Invalid reference question options or key")
    return references(question)


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings = 0
        self.titles = 0
        self.canonicals = []
        self.descriptions = []
        self.links = []
        self.scripts = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.headings += 1
        elif tag == "title":
            self.titles += 1
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonicals.append(a.get("href"))
        elif tag == "meta" and a.get("name") == "description":
            self.descriptions.append(a.get("content"))
        elif tag == "a":
            self.links.append(a.get("href"))
        elif tag == "script":
            self.scripts += 1


def render_page(prefix, route, title, description, heading, body, shell, private=False):
    """Reuse the actual SSC workspace shell, with visible, useful HTML before JS.

    The base points at the deployment root; the native route stays in the
    address bar. Only editorial body links need rebasing from the route.
    """
    canonical = ORIGIN + route
    def rebase(m):
        href = m.group(1)
        from html import unescape
        target = urlsplit(urljoin(canonical, unescape(href)))
        if target.netloc != urlsplit(ORIGIN).netloc:
            return m.group(0)
        root_href = "./" + target.path.lstrip("/")
        if target.query:
            root_href += "?" + target.query
        if target.fragment:
            root_href += "#" + target.fragment
        return 'href="' + e(root_href) + '"'
    body = re.sub(r'href="([^"]+)"', rebase, body)
    html = re.sub(r"<title>[^<]*</title>", lambda _: "<title>"+e(title)+"</title>", shell, count=1)
    html = re.sub(r'<meta name="description" content="[^"]*">',
                  lambda _: '<meta name="description" content="'+e(description)+'">', html, count=1)
    index_canonical=ORIGIN+"/ssc/mock-tests/" if private else canonical
    robots='<meta name="robots" content="noindex, follow">' if private else ''
    html = html.replace('</head>', f'{robots}<link rel="canonical" href="{e(index_canonical)}"><link rel="stylesheet" href="./public-study.css?v=4-ssc-pattern-comparison"></head>', 1)
    html = html.replace('<head>', f'<head><base href="{prefix}">', 1)
    html = html.replace('class="exam-workspace-page"', 'class="exam-workspace-page public-study-page ssc-native-page"', 1)
    html = html.replace('href="#exam-main"', 'href="./'+route.lstrip('/')+'#exam-main"', 1)
    html = html.replace('id="exam-brand-home" href="./exams.html?exam=all"', 'id="exam-brand-home" href="./ssc/"', 1)
    html = html.replace('id="exam-brand-context">EXAMS', 'id="exam-brand-context">SSC', 1)
    # Useful native links even when JavaScript is disabled; the shared
    # frame() replaces these with the existing responsive navigation.
    static_nav = ''.join(link(href, label) for href,label in (
        ("./ssc/", "Home"), ("./exams.html?exam=ssc&library=1", "Library"), ("./ssc/mock-tests/", "Mock series"),
        ("./exams.html?exam=ssc&progress=1", "My Progress"), ("./exams.html?exam=ssc&metrics=1", "Metrics")))
    html = html.replace('id="exam-navigation" aria-label="Main navigation"></nav>',
                        'id="exam-navigation" aria-label="Main navigation">'+static_nav+'</nav>', 1)
    if private:
        body = f'<div data-paper-fallback>{body}</div>'
    guide = (f'<main id="exam-main"><article id="ssc-native-guide" class="policy-article ssc-native-guide">'
             f'<h1>{e(heading)}</h1>{body}'
             '<p>Independent educational study resource, not the Staff Selection Commission or an official examination service. '
             f'{link("./editorial.html", "Editorial policy")} · {link("./contact.html", "Report a question or correction")} · '
             f'{link("https://ssc.gov.in/", "Official SSC portal")}.</p></article></main>')
    html,n = re.subn(r'<main id="exam-main">[\s\S]*?</main>', lambda _: guide, html, count=1)
    need(n==1, "Shared exam workspace main missing")
    parser = PageParser()
    parser.feed(html)
    template_parser = PageParser()
    template_parser.feed(shell)
    need(parser.headings == parser.titles == 1 and parser.canonicals == [index_canonical]
         and parser.descriptions == [description] and 130 <= len(description) <= 160
         and parser.scripts == template_parser.scripts and parser.scripts > 0,
         "Invalid public page metadata or shared script parity: " + route)
    for href in parser.links:
        parsed = urlsplit(href)
        need(not parsed.scheme or (parsed.scheme == "https" and bool(parsed.netloc)), "Unsafe generated link")
    return html


def build(site, guides_path=None):
    site = Path(site)
    data = json.loads((site/"ssc-catalog.json").read_text(encoding="utf-8"))
    guide_catalog = json.loads(Path(guides_path or site.parent/"deployment/ssc/chapter-landing-guides.json").read_text(encoding="utf-8"))
    need(data.get("schema") == 1 and data.get("exam") == "ssc" and guide_catalog.get("schema") == 1,
         "SSC public catalog or guides schema mismatch")
    guides = guide_catalog["chapters"]
    chapters = data["chapters"]
    ids = [chapter["id"] for chapter in chapters]
    need(all(safe_id(cid) for cid in ids) and len(ids) == len(set(ids)) and set(ids) == set(guides),
         "Review changed SSC chapter inventory before publishing native landings")
    questions = data["questions"]
    by_id = {q["id"]: q for q in questions}
    practice = [q for q in questions if q.get("purpose", "practice") == "practice"]
    mocks = data["mocks"]
    # Held New Year special overlay: no partial or accidental public shell.
    # A separate reviewed all-five admission PR must replace this hold with
    # an exact release proof (including Nursing, language, scoring and native routes).
    held_new_year = {"cgl-2026-tier1-mock-14", "chsl-2026-tier1-mock-08",
                     "mts-2025-cbe-new-year-2027", "cpo-2026-paper1-new-year-2027"}
    if any(m.get("id") in held_new_year for m in mocks):
        import subprocess
        proof=Path(__file__).resolve().parents[1]/"deployment/holiday-special/release-proof.cjs"
        need(proof.is_file(), "New Year special release proof missing")
        subprocess.run(["node",str(proof)],check=True)
        need({m.get("id") for m in mocks if m.get("id") in held_new_year}==held_new_year,"Partial New Year SSC inventory")
    gd_published = any(m["seriesId"].startswith("gd-") for m in mocks)
    mock_desc = mock_description(gd_published)
    need(len(by_id) == len(questions) == data["questionCount"]
         and len(practice) == data["practiceQuestionCount"]
         and len(questions) - len(practice) == data["mockQuestionCount"]
         and sum(m["questions"] for m in mocks) == data["mockQuestionCount"]
         and bool(mocks), "SSC counts or published mock inventory inconsistent")
    paths = public_paths(ids)
    sitemap = [p.text for p in ET.parse(site/"sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    need(len(sitemap) == len(set(sitemap))
         and {u for u in sitemap if u.startswith(ORIGIN + "/ssc/")} == {ORIGIN+p for p in paths},
         "SSC sitemap does not match exact static landing routes")
    footer_source = (site/"exams.html").read_text(encoding="utf-8")
    footer = re.search(r"<footer\b[\s\S]*?</footer>", footer_source)
    need(footer is not None, "Missing shared exam footer")
    shell = footer_source
    counts = {cid: sum(q["chapterId"] == cid for q in practice) for cid in ids}
    need(all(counts[cid] >= 3 for cid in ids) and sum(counts.values()) == len(practice),
         "Missing reviewed SSC chapter practice")
    need(all(chapter["subject"] in SUBJECTS for chapter in chapters), "Unknown SSC subject")
    pages = {}
    groups = []
    for subject, label in SUBJECTS.items():
        rows = []
        for ch in chapters:
            if ch["subject"] == subject:
                cid = ch["id"]
                rows.append(f'<li class="public-study-card"><a href="chapters/{e(cid)}/"><strong>{e(ch["name"])}</strong><span>{counts[cid]} practice questions</span></a></li>')
        if rows:
            groups.append(f'<h3>{e(label)}</h3><ul class="public-study-grid">{"".join(rows)}</ul>')
    home = (f'<p>Prepare for SSC recruitment exams using free, independent practice resources. '
            f'The current catalogue provides {len(practice)} chapter practice questions across {len(ids)} chapters, '
            f'plus {len(mocks)} published full mock tests containing {data["mockQuestionCount"]} separate mock questions.</p>'
            '<p>Begin with a chapter guide and work through its interactive practice questions. '
            'Use the interactive library for the complete available practice, then take a mock to work on timing. '
            'Coverage varies by chapter; this is not a claim of complete syllabus coverage or official previous-year papers.</p>'
            f'<p>{link(workspace("../", library=1), "Open SSC practice library")} · {link("mock-tests/", "Browse SSC mock tests")}</p>'
            + published_mock_overview(mocks)
            + f'<h2>Study chapters by subject</h2>{"".join(groups)}'
            + common_syllabus_section()
            + '<h2>How to use the study guides</h2><p>Start by recalling the topic rule without looking at the answer. '
            'Try a question, read its explanation after checking your answer, and work through another in the practice library. '
            'Use full mock tests when ready to practise multiple sections together. Review the official exam notice for current eligibility, syllabus and exam rules.</p>'
            f'<p>{link("../exams.html?exam=all", "Browse other exams")} · {link("../nursing/", "Nursing study library")}</p>')
    pages["index.html"] = render_page("../", "/ssc/", "SSC 2027 Preparation: Free MCQs & Mock Tests | JustMockAI",
                                      HOME_DESCRIPTION, "SSC exam preparation for 2027", home, shell)

    titles = set()
    descriptions = {HOME_DESCRIPTION, mock_desc}
    sample_seen = set()
    for ch in chapters:
        cid, name = ch["id"], ch["name"]
        guide = guides[cid]
        need(all(isinstance(guide.get(k), str) and guide[k].strip()
                 for k in ("intro", "revision", "mistake", "description"))
             and len(" ".join(guide[k] for k in ("intro", "revision", "mistake")).split()) >= 70,
             "Thin or missing chapter guide: " + cid)
        sample_ids = guide["sampleIds"]
        topics = {topic["id"]: topic["name"] for topic in ch["topics"]}
        need(len(sample_ids) == len(set(sample_ids)) == 3 and not sample_seen.intersection(sample_ids),
             "Review three exact original sample IDs per chapter")
        sample_seen.update(sample_ids)
        topic_counts = {}
        for q in practice:
            if q["chapterId"] == cid:
                need(q["topicId"] in topics and q.get("reviewed") is True, "Invalid chapter topic or review status")
                topic_counts[q["topicId"]] = topic_counts.get(q["topicId"], 0) + 1
        source_refs = []
        for qid in sample_ids:
            q = by_id.get(qid, {})
            need(q.get("chapterId") == cid and q.get("topicId") in topic_counts, "Missing or moved chapter example")
            for reference in reviewed_references(q):
                if reference not in source_refs:
                    source_refs.append(reference)
        prefix = "../../../"
        source_links = " · ".join(link(url, label) for url, label in source_refs)
        topic_rows = "".join(f'<li>{link("?"+urlencode({"topic":tid}), topics[tid])} · {total} questions</li>'
                             for tid,total in topic_counts.items())
        nearby = [item for item in chapters if item["subject"] == ch["subject"] and item["id"] != cid][:3]
        nearby_links = "".join(f'<li>{link("../"+item["id"]+"/", item["name"])}</li>' for item in nearby)
        body = (f'<nav data-ssc-fallback aria-label="Breadcrumb">{link("../../", "SSC preparation")} / {e(name)}</nav>'
                f'<p>{e(guide["intro"])}</p><div data-ssc-fallback><p>{counts[cid]} reviewed original practice questions available in this chapter. Enable JavaScript to practise and check answers here.</p>'
                f'<h2>Available practice topics</h2><ul>{topic_rows}</ul></div>'
                f'<h2>How to revise {e(name)}</h2><p>{e(guide["revision"])}</p><h2>Common mistake to avoid</h2><p>{e(guide["mistake"])}</p>'
                f'<p><strong>Reviewed references:</strong> {source_links}. The practice questions are original, not official previous-year papers.</p>'
                f'<p>Previous-year paper access: {link("https://ssc.gov.in/home/answer-key", "SSC public answer-key announcements")}. '
                'Access to official papers or response sheets may be time-limited. JustMockAI does not host exact official previous-year questions here or collect candidate login details.</p>'
                f'<p>{link("../../mock-tests/", "SSC mock tests")} · {link("../../", "All SSC chapters")}</p>'
                + (f'<h2>Related chapters</h2><ul>{nearby_links}</ul>' if nearby else ''))
        title, description = metadata(name, guide)
        need(title not in titles and description not in descriptions, "Duplicate SSC static metadata")
        titles.add(title)
        descriptions.add(description)
        path = f"chapters/{cid}/index.html"
        pages[path] = render_page(prefix, f"/ssc/chapters/{cid}/", title, description, name, body, shell)

    rows = []
    saved_route='/ssc/mock-tests/saved/'
    private_paths={saved_route}
    saved_description='Open an existing mock test attempt or completed result saved on this device. No new exam starts from this local recovery route when no attempt is found.'
    pages['mock-tests/saved/index.html']=render_page('../../../',saved_route,'Saved SSC mock | JustMockAI',saved_description,'Saved SSC mock','<p>Enable JavaScript to open the existing saved test from this device.</p><p>'+link('/ssc/mock-tests/','Back to Mock Series')+'</p>',shell,private=True)
    series_rows={}
    for mock in mocks:
        need(safe_id(mock["id"]) and safe_id(mock["seriesId"]) and safe_id(mock["profileId"]),
             "Invalid published SSC mock route")
        profile_id=mock["seriesId"]
        need(mock["profileId"]==profile_id and (re.fullmatch(re.escape(profile_id)+r"-mock-[0-9]{2,3}",mock["id"]) or {"mts-2025-cbe-new-year-2027":"mts-2025-cbe","cpo-2026-paper1-new-year-2027":"cpo-2026-paper1"}.get(mock["id"])==profile_id), "Stable mock identifier mismatch")
        href = mock["id"]+"/"
        series_rows.setdefault(profile_id,[]).append(mock)
        paper_route="/ssc/mock-tests/"+mock["id"]+"/"
        for result in (False,True):
            route=paper_route+("result/" if result else "")
            need(route not in private_paths,"Duplicate SSC private mock identity")
            private_paths.add(route)
            body=(f'<p>{e(mock["title"])} · {mock["questions"]} questions · {mock["minutes"]} minutes.</p>'
                  + ('<p>Enable JavaScript to view a completed result saved on this device. No new test starts here.</p>' if result else
                     '<p>Enable JavaScript to see practice availability, read the instructions and open an eligible paper or resume a saved attempt.</p>')
                  + f'<p>{link("/ssc/mock-tests/"+profile_id+"/","Back to Mock Series")} · {link("/ssc/mock-tests/","Browse all SSC series")}</p>')
            heading=mock["title"]+(" result" if result else "")
            desc="Open this independent SSC practice paper using the reviewed exam format. Completed test results and saved attempts are available only on your device."
            pages[route.removeprefix("/ssc/")+"index.html"]=render_page("../"*len(route.strip("/").split("/")),route,heading+" | JustMockAI",desc,heading,body,shell,private=True)
        if mock.get("timedWindows"):
            labels, offset = [], 0
            penalties = mock["subjectPenalties"]
            for window in mock["timedWindows"]:
                size = len(window["subjects"])
                values = penalties[offset:offset+size]
                offset += size
                need(size > 0 and len(values) == size and all(isinstance(v, (int, float)) and v >= 0 for v in values),
                     "Invalid grouped SSC marking")
                def penalty_text(value):
                    return "no negative marking" if value == 0 else f"−{value} incorrect"
                text = penalty_text(values[0]) if len(set(values)) == 1 else ", ".join(f"{subject}: {penalty_text(value)}" for subject, value in zip(window["subjects"], values))
                labels.append(f'{window["label"]}: {text}')
            need(offset == len(penalties), "Invalid grouped SSC marking coverage")
            marking = "; ".join(labels)
        else:
            marking = f'−{mock["penalty"]} incorrect'
        rows.append(f'<li class="public-study-card"><a href="{e(href)}"><strong>{e(mock["title"])}</strong><span>{mock["questions"]} questions · {mock["minutes"]} minutes · '
                    f'+{e(mock["correctMarks"])} correct, {e(marking)}</span></a></li>')
    for profile_id,series_mocks in series_rows.items():
        route="/ssc/mock-tests/"+profile_id+"/"
        need(route not in private_paths,"Duplicate SSC private series identity")
        private_paths.add(route)
        title=series_mocks[0]["seriesTitle"]
        body='<p>Enable JavaScript to see the current practice release windows and existing attempts.</p><ul class="public-study-grid">'+''.join(
            f'<li>{link("/ssc/mock-tests/"+m["id"]+"/",m["title"])}</li>' for m in series_mocks)+'</ul><p>'+link("/ssc/mock-tests/","All SSC mock series")+'</p>'
        desc="Choose a published independent SSC exam-pattern mock test. View current practice availability, review the instructions, and revisit previously saved results."
        pages[route.removeprefix("/ssc/")+"index.html"]=render_page("../../../",route,title+" | JustMockAI",desc,title,body,shell,private=True)
    mock_body = (f'<nav aria-label="Breadcrumb">{link("../", "SSC preparation")} / Mock tests</nav>'
                 f'<p>Practise using {len(mocks)} published original full mock tests containing {data["mockQuestionCount"]} questions. '
                 'Each test displays its applicable profile, duration and marking scheme. Some published tests have scheduled 48-hour practice windows; upcoming papers unlock at the listed IST start time, while past papers remain open. These tests are independent practice papers, not official previous-year examinations.</p>'
                 '<p>Use these published 2025/2026 exam-pattern practice papers for your SSC CGL, CHSL, MTS and CPO 2027 preparation. '
                  + ('SSC GD 2027 preparation mocks are available. ' if gd_published else 'SSC GD 2027 mocks are coming soon. ')
                  + 'Check the newest official notice for any pattern changes before your exam.</p>'
                 + published_mock_overview(mocks)
                 + compare_mock_series(series_rows, reviewed_mock_profiles())
                 + f'<div data-ssc-fallback><h2>Published full mock tests</h2><ul class="public-study-grid">{"".join(rows)}</ul></div>'
                 '<h2>How to use a mock test</h2><p>Read the instructions and choose the available practice or simulation mode before starting. '
                 'Review unanswered or marked questions using the question navigation, subject to the selected mode. '
                 'Strict mode follows the listed sectional timing rules; flexible practice allows you to practise at your own pace. '
                 'Check your score, answer explanations and mistakes after submitting a test, then revise the weaker topics separately.</p>'
                 f'<p>{link(workspace("../../", mocks=1), "Open the mock test workspace")} · {link("../", "Revise SSC chapter practice")}</p>')
    pages["mock-tests/index.html"] = render_page("../../", "/ssc/mock-tests/", "Free SSC Mock Tests for 2027 Preparation | JustMockAI",
                                                 mock_desc, "Free SSC mock tests for 2027 preparation", mock_body, shell)
    need(len(pages) == len(paths)+len(private_paths) and len(sample_seen) == 3 * len(ids), "Incomplete SSC static inventory")
    # Verify every generated internal link against an exact landing or existing
    # static workspace/trust file; external links have already been validated.
    for path, html in pages.items():
        parser = PageParser()
        parser.feed(html)
        canonical = ORIGIN + "/ssc/" + path.removesuffix("index.html")
        for href in parser.links:
            target = urlsplit(urljoin(ORIGIN + "/", href))
            if target.netloc != urlsplit(ORIGIN).netloc:
                continue
            if target.path.startswith("/ssc/"):
                need(target.path in set(paths)|private_paths and (not target.query or (target.path.startswith("/ssc/chapters/") and re.fullmatch(r"topic=[a-z0-9]+(?:-[a-z0-9]+)*", target.query))), "Broken SSC canonical link: " + href)
            else:
                need(target.path in {"/", "/nursing/", "/exams.html", "/editorial.html", "/contact.html",
                                     "/about.html", "/privacy.html", "/terms.html", "/disclaimer"}
                     and ((target.path == "/nursing/" and not target.query and (site/"nursing/index.html").is_file()) or (site/target.path.lstrip("/")).is_file() or (site/(target.path.lstrip("/")+".html")).is_file()), "Broken shared-site link: " + href)
    destination = site/"ssc"
    need(not destination.is_symlink() and (not destination.exists() or
         ((destination/MARKER).is_file() and not (destination/MARKER).is_symlink())),
         "Refusing to overwrite non-generated SSC pages")
    with tempfile.TemporaryDirectory(prefix=".ssc-landings-", dir=site) as temp:
        stage = Path(temp)/"ssc"
        stage.mkdir()
        (stage/MARKER).write_text("Generated by build-ssc-landings.py\n", encoding="utf-8")
        for path, html in pages.items():
            target = stage/path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(html, encoding="utf-8")
        if destination.exists():
            shutil.rmtree(destination)
        stage.rename(destination)
    print(f"STATIC SSC LANDINGS: {len(pages)} distinct HTML pages; {len(sample_seen)} source-checked reference questions (not rendered); "
          f"{len(mocks)} published mock links", flush=True)


if __name__ == "__main__":
    build(Path(__file__).resolve().parent)
