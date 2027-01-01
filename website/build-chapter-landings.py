"""Generate useful, crawlable chapter overview HTML from the exact published inventory.

The Markdown and compiled banks retain their historical identifiers. These pages
are real public HTML, not per-question doorway pages or duplicate answer banks.
"""
from html import escape
from importlib import import_module
native_routes = import_module('build-nursing-study-routes')
from pathlib import Path
from urllib.parse import quote, urlsplit, parse_qs
from html.parser import HTMLParser
import json
import re
import shutil
import tempfile
from xml.etree import ElementTree as ET

ORIGIN = "https://www.justmockai.com"
# Editorially written study guidance, not clinical treatment instructions.
GUIDES = {
    "Anatomy-and-Physiology": ("Revise the structures and functions of the body together, from cells and tissues to organ systems. Relate normal physiology to changes you may observe while assessing a patient.", "Draw a simple organ-system pathway, identify its normal function, then explain how an abnormal finding might arise."),
    "Biochemistry-and-Pathology": ("Connect basic biochemistry with disease processes. Organize revision around metabolism, cellular injury, inflammation and laboratory findings rather than treating every biochemical term as a separate fact.", "Compare the normal process with the abnormal process and record which test or symptom would help distinguish them."),
    "Cardiovascular-System": ("Study circulation, cardiac assessment, common heart disorders and patient monitoring as connected topics. Give attention to recognizing deterioration and the nursing priorities behind cardiovascular observations.", "Practise separating a patient's symptoms, measured observations and the immediate nursing priority; review common rhythm and circulation terms."),
    "Child-Health-Nursing": ("Build revision around child development, age-appropriate assessment, family-centred care and common pediatric conditions. Adapt nursing decisions to the child's developmental stage, not just an adult care plan scaled down.", "For each condition, identify the age group, signs requiring urgent assessment, family education and follow-up priorities."),
    "Communicable-and-Tropical-Diseases": ("Study transmission, prevention, recognition and management principles for infections relevant to nursing practice. Keep disease-specific public health guidance separate from general infection-control principles.", "Create a comparison sheet of transmission routes, prevention measures and the need for referral or reporting."),
    "Community-Health-Nursing": ("Review the work of nurses in primary care, community assessment, prevention, health promotion and Indian public health programmes. Connect programme knowledge to practical service delivery and referral.", "For each programme, identify the eligible population, the service offered and the responsibilities of the community health worker or nurse."),
    "Emergency-and-Critical-Care-Nursing": ("Focus on the priorities of urgent assessment, resuscitation principles, close monitoring and escalation of deteriorating patients. Distinguish immediate safety actions from investigations and later treatment decisions.", "Use short scenarios to practise identifying the most urgent concern, calling for help and checking the patient's response."),
    "Endocrine-System": ("Study hormone function, feedback mechanisms, diabetes care and other endocrine disorders together. Connect changes in assessment findings with the underlying condition and monitoring needs.", "Compare the signs of hormone excess and deficiency, then review which observation or test informs the next step."),
    "Eye-and-ENT-Nursing": ("Revise assessment of the eye, ear, nose and throat alongside common disorders, sensory impairment and safe support for patients. Distinguish routine care from symptoms needing urgent specialist review.", "Compare symptoms across related conditions and note the purpose of each assessment or nursing intervention."),
    "Fluids-Electrolytes-and-Acid-Base": ("Learn how fluid balance, electrolyte changes and acid-base interpretation relate to clinical monitoring. Use calculations in context rather than memorizing numbers without understanding their purpose.", "Work through fluid balance and interpretation examples step by step, noting units and the need to reassess abnormal findings."),
    "Gastrointestinal-System": ("Study digestion and absorption, common gastrointestinal disorders, nutritional implications and nursing assessment. Connect the location of a problem with symptoms, investigations and supportive care.", "Compare fluid losses, abdominal symptoms and nutrition needs across common conditions; practise recognizing when further assessment is required."),
    "General-Knowledge-and-Aptitude": ("Review general knowledge and aptitude separately from clinical nursing topics. Use this collection for examinations with a general component and check the applicable official exam notice before allocating study time.", "Practise short reasoning, calculation and general-awareness sets; review the method rather than memorizing a guessed option."),
    "Geriatric-Nursing": ("Revise care of older adults with attention to functional ability, medicines, nutrition, mobility, communication and safety. Consider independence and individual preferences alongside medical conditions.", "For each scenario, identify what changed from the person's usual function and the support needed to maintain dignity and safety."),
    "Gynecological-and-Reproductive-Nursing": ("Study reproductive health, common gynecological conditions, counselling and appropriate assessment. Keep prevention, symptom recognition and referral decisions distinct.", "Compare reproductive health conditions by presentation, the purpose of assessment and the patient's education needs."),
    "Hematology-and-Blood-Disorders": ("Connect the function of blood cells and clotting with common hematological conditions, monitoring and transfusion-related nursing responsibilities. Pay attention to the meaning of laboratory findings.", "Build a comparison of anemia, bleeding and clotting disorders, including the reason for monitoring and safety checks."),
    "Hepatobiliary-and-Pancreatic-System": ("Revise the roles of the liver, bile ducts, gallbladder and pancreas, then connect those functions to common disease presentations and supportive nursing care.", "Organize revision by organ, symptom pattern, nutritional concern and assessment findings instead of learning isolated terms."),
    "Immunology-Allergy-and-Rheumatology": ("Study immune responses, allergic disorders, inflammatory and rheumatological conditions with a focus on assessment, observation and the effect of disease on everyday function.", "Compare different immune mechanisms and the nursing observations that would prompt review, particularly when symptoms change."),
    "Infection-Control-and-Microbiology": ("Learn the relationship between microorganisms, routes of spread, standard precautions, hand hygiene and safe clinical practice. Review why each preventive action is appropriate for a particular situation.", "Use clinical scenarios to distinguish routine precautions, added precautions and correct handling of equipment or specimens."),
    "Integumentary-System-and-Burns": ("Revise skin assessment, wound care, pressure injury and burns together. Understand the role of assessment, prevention, monitoring and patient comfort in maintaining skin integrity.", "Compare wound descriptions, risk factors and observation priorities; focus on what should be assessed before selecting a care approach."),
    "Mental-Health-Nursing": ("Study therapeutic communication, mental health assessment, common psychiatric conditions, safety and recovery-oriented support. Keep a person's experience and individual needs central to revision.", "Practise choosing supportive communication and distinguishing routine care from a situation requiring urgent risk assessment."),
    "Musculoskeletal-System": ("Revise the structure and function of bones, joints and muscles, common injuries and mobility-related nursing care. Connect assessment findings with safe movement and rehabilitation.", "Compare typical presentations of bone, joint and soft-tissue disorders and review the purpose of neurovascular checks."),
    "Neonatal-Nursing": ("Focus on transition after birth, newborn assessment, feeding, thermoregulation and common neonatal concerns. Relate the newborn's age and condition to appropriate monitoring and support.", "Practise identifying newborn observations, developmental context, family education and when specialist assessment is needed."),
    "Nervous-System": ("Start with neurons, central and peripheral nervous system organization, cranial nerves and normal sensory and motor function. Use these foundations to support later neurological nursing revision.", "Trace a normal signal pathway and identify the function of the related structure before reviewing a clinical scenario."),
    "Neurological-System": ("Review neurological disorders, changes in consciousness, seizure care and neurological assessment. Connect findings with changes in function and the need for monitoring or escalation.", "Practise describing neurological findings clearly, distinguishing baseline from a new change and identifying the next nursing priority."),
    "Nursing-Foundations": ("Study the principles underpinning safe nursing care: assessment, care planning, communication, medication and procedure safety, documentation and daily patient support. Build confident fundamentals before tackling complex clinical scenarios.", "For each skill, explain its purpose, the safety checks before it begins, and the observations or documentation needed afterward."),
    "Nursing-Management-and-Education": ("Review organization of nursing services, leadership, delegation, supervision and learning principles. Connect professional responsibilities to safe team work and patient education.", "Use workplace examples to distinguish planning, coordination, accountability and evaluation."),
    "Nursing-Research-and-Statistics": ("Study research designs, sampling, basic statistics, evidence interpretation and ethical research practice. Learn why a method is selected and what conclusions its results support.", "Work through examples of variable types, study design selection and simple calculations; explain the interpretation in your own words."),
    "Nutrition-and-Dietetics": ("Review nutrients, balanced intake, nutritional assessment and dietary support in common clinical conditions. Link a person's nutritional needs to their age, health and ability to eat safely.", "Compare dietary goals and monitoring needs across conditions, and practise simple nutrition calculations when relevant."),
    "Obstetric-and-Midwifery-Nursing": ("Study antenatal, intrapartum and postnatal care alongside maternal assessment, newborn considerations and safe referral. Organize revision by stage of pregnancy and birth.", "For each stage, identify routine observations, warning signs, support for the woman and the appropriate escalation pathway."),
    "Oncology-and-Palliative-Care": ("Review cancer care, treatment-related nursing observations, comfort, communication and palliative support. Keep symptom management and the person's preferences alongside disease knowledge.", "Compare treatment side effects and monitoring needs; include comfort measures, coordination and communication in scenario revision."),
    "Perioperative-Nursing": ("Study care before, during and after procedures, including preparation, verification, infection prevention, monitoring and recovery. Understand the reason for each safety step.", "Separate preoperative checks, intraoperative responsibilities and postoperative observations; review how information is handed over."),
    "Pharmacology": ("Focus on medicine classes, their purpose, adverse effects, administration and the nursing checks that support safe use. Connect medication knowledge to assessment and monitoring.", "For each medicine class, revise its usual indication, important safety considerations and the observation that would prompt clarification or review."),
    "Professional-Ethics-Law-and-Informatics": ("Study professional accountability, informed consent, confidentiality, ethical decisions, documentation and safe handling of clinical information. Keep legal duties and clinical responsibilities distinct.", "Use scenarios to identify whose decision is required, what information should be protected and the correct escalation or documentation pathway."),
    "Psychology-and-Sociology": ("Review human behaviour, learning, memory, motivation, development and social influences on health. Connect the terms to patient communication, education and care.", "Use everyday examples to distinguish similar psychological or social concepts, then explain them in your own words."),
    "Renal-and-Urinary-System": ("Study kidney function, urinary assessment, fluid balance and common renal or urinary conditions. Connect changes in output and laboratory findings to nursing monitoring and referral.", "Compare renal and urinary presentations, record the purpose of each observation and practise interpreting trends rather than isolated measurements."),
    "Respiratory-System": ("Review breathing mechanics, gas exchange, common respiratory disorders and nursing assessment. Connect oxygenation and ventilation findings with supportive care, monitoring and escalation.", "Use scenarios to distinguish impaired oxygenation from ventilation problems, review respiratory observations, and identify the priority for reassessment."),
}
ROUTE_PREFIX = "../../"
MARKER = ".generated-chapter-landings"


def e(value):
    return escape(str(value), quote=True)


def slug(chapter):
    if not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", chapter):
        raise ValueError("Invalid chapter identifier")
    return chapter.lower()


def doc_href(path):
    return ROUTE_PREFIX + native_routes.preferred_path(path).lstrip('/')


class OverviewParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.canonicals = []
        self.headings = 0
        self.description = []
        self.scripts = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a":
            self.links.append(a.get("href", ""))
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonicals.append(a.get("href"))
        elif tag == "h1":
            self.headings += 1
        elif tag == "meta" and a.get("name") == "description":
            self.description.append(a.get("content"))
        elif tag == "script":
            self.scripts += 1


def build(site):
    metrics = json.loads((site / "study-metrics.json").read_text(encoding="utf-8"))
    catalog = json.loads((site / "site-catalog.json").read_text(encoding="utf-8"))
    directories = catalog["directories"]
    planned_native = native_routes.plan_routes(site, catalog)
    chapters = metrics["chapters"]
    example_catalog = json.loads((site.parent/"deployment/chapter-landing-examples.json").read_text(encoding="utf-8"))
    assert example_catalog["schema"] == 1
    examples = example_catalog["examples"]
    ids = [c["id"] for c in chapters]
    if len(ids) != len(set(ids)) or set(ids) != set(GUIDES):
        raise ValueError("Review the editorial chapter guides before publishing a changed chapter list")
    route_source=(site/"study-routes.js").read_text(encoding="utf-8")
    overview_ids=re.search(r'const OVERVIEW_IDS=Object.freeze\((\[[^\n]+\])\);',route_source)
    if not overview_ids or json.loads(overview_ids.group(1))!=sorted(json.loads(overview_ids.group(1))) or set(json.loads(overview_ids.group(1)))!=set(ids) or len(json.loads(overview_ids.group(1)))!=len(ids):
        raise ValueError("Canonical overview binding list must exactly match published chapter inventory")
    if len({slug(c) for c in ids}) != len(ids):
        raise ValueError("Duplicate public chapter URL")
    directory = (site / "study-directory.html").read_text(encoding="utf-8")
    footer = re.search(r"<footer\b[\s\S]*?</footer>", directory).group()
    footer = re.sub(r'(href|src)="\./', r'\1="../../', footer)
    directory_parser = OverviewParser()
    directory_parser.feed(directory)
    wanted = { "./nursing/" + slug(c) + "/" for c in ids }
    if not wanted.issubset(set(directory_parser.links)):
        raise ValueError("A public chapter page is missing its directory link")
    locations = [p.text for p in ET.parse(site/"sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    chapter_locations = {ORIGIN + "/nursing/"} | {ORIGIN + "/nursing/" + slug(c) + "/" for c in ids}
    if len(locations) != len(set(locations)) or {p for p in locations if p.startswith(ORIGIN+"/nursing/")} != chapter_locations or any("?doc=" in p for p in locations):
        raise ValueError("Canonical chapter sitemap does not match the static landing inventory")

    def exists(path):
        if not path.startswith("Chapters/") or any(part in (".", "..") for part in path.split("/")):
            return False
        if path.endswith("/"):
            return path.rstrip("/") in directories
        return path.endswith(".md") and (site/"source-cache"/path).is_file()

    def doc_link(path, label):
        if not exists(path):
            raise ValueError("Missing chapter study destination: " + path)
        return f'<a href="{e(doc_href(path))}">{e(label)}</a>'

    def editorial_example(chapter):
        item=examples.get(chapter["id"])
        if not item:
            return ""
        # A static excerpt does not become a new question, scored unit or exam.
        source=site.parent/item["path"]
        raw=source.read_bytes()
        from hashlib import sha1
        assert sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==item["blob"], "Reviewed sample source changed"
        assert any(r["path"]==item["path"] and r["category"]=="mcq" and r["scoreable"]>0 for r in chapter["records"]), "Only active original topic practice is eligible"
        md=raw.decode("utf-8")
        match=re.search(r"(?ms)^### Q\d+\. (.+?)(?=^### Q\d+\.)",md)
        assert match and item["stem"] == match.group(1).splitlines()[0].strip(), "Reviewed sample stem differs"
        header = md[:match.start()]
        assert "original" in header.lower() and len(item["options"])==4 and item["answer"] in "ABCD"
        assert not re.search(r"(?:study-ready|isolated|unreleased) candidate|candidate pending|awaiting (?:independent )?review|independent (?:review|validation) (?:is )?pending|not (?:yet )?(?:released|published)|publication subject to validation|semantic clearance pending", header, re.I), "Unreleased source is not an editorial example"
        question=match.group(0).split("<details",1)[0]
        options=re.findall(r"(?m)^\s*(?:[-*+]\s+)?(?:\*\*)?([A-D])[.)](?:\*\*)?\s+(.+?)\s*$",question)
        assert [letter for letter, _ in options]==list("ABCD") and [text for _, text in options]==item["options"], "Reviewed sample choices differ"
        assert re.search(r"\*\*Correct(?: answer)?:\s*"+item["answer"]+r"\.",match.group(0))
        assert urlsplit(item["url"]).scheme=="https"
        choices="".join("<li>"+e(option)+"</li>" for option in item["options"])
        key=item["answer"]+". "+item["options"]["ABCD".index(item["answer"])]
        editor = example_catalog["editor"]
        if editor == "SarkariPe editorial project":
            editor = "project editorial team"  # Preserve the original evidence and review date.
        return f'<section class="study-example"><h2>Try an original practice question</h2><p>{e(item["stem"])}</p><ol type="A">{choices}</ol><details><summary>Answer and explanation</summary><p><strong>{e(key)}</strong></p><p>{e(item["why"])}</p></details><p>Read the source guidance: <a href="{e(item["url"])}">{e(item["source"])}</a>.</p><p>{doc_link(item["path"],"Practise the full question bank")}. This is an example from the existing bank, not an additional question.</p><p><small>Source checked {e(example_catalog["sourceChecked"])} by the {e(editor)}. Not a clinician certification.</small></p></section>'

    def section(chapter, heading, categories, folder, labels):
        records = [r for r in chapter["records"] if r["category"] in categories and r["scoreable"] > 0]
        if not records:
            return ""
        count = sum(r["scoreable"] for r in records)
        lead = f'<h2>{e(heading)}</h2><p>{count:,} scoreable question slots in {len(records):,} available {e(labels)}.</p>'
        direct = "Chapters/" + chapter["id"] + "/" + folder + "/"
        if exists(direct):
            lead += "<p>" + doc_link(direct, "Browse " + heading.lower()) + "</p>"
        # A few representative *active* banks help a visitor choose what to study.
        # Imported source titles are excluded from these examples.
        samples = [r for r in records if r["category"] not in ("imported", "embedded")][:5]
        if not samples:
            samples = records[:1]
        lead += "<ul>" + "".join("<li>" + doc_link(r["path"], r["title"]) + f' <small>({r["scoreable"]:,} questions)</small></li>' for r in samples) + "</ul>"
        return lead

    destination = site / "nursing"
    if destination.is_symlink():
        raise ValueError("Unsafe generated page destination")
    if destination.exists() and not (destination/MARKER).is_file():
        raise ValueError("Refusing to overwrite a non-generated nursing directory")

    # Generate the native mock target before chapter links are checked.
    # Native NORCET overview links only to exact active timed records, never draft/archived papers.
    series=metrics["masterSeries"]
    active=series["records"]
    assert len(active)==series["banks"] and sum(r["slots"] for r in active)==series["slots"]
    mains=[row for row in active if row["profile"]=="norcet-mains-practice"]
    assert mains, "NORCET full-mock page requires released Mains practice papers"
    mains_slots=sum(row["scoreable"] for row in mains)
    mains_summary=f'{len(mains)} full NORCET Mains mock tests are published, with {mains_slots:,} scored practice question slots.'
    other_count=len(active)-len(mains)
    if other_count:
        mains_summary += f' The catalog also includes {other_count} other full NORCET practice tests.'
    def stable_paper_id(row):
        profile=row["profile"]
        if (profile=="norcet-mains-practice" and row.get("format")=="nursing-json-v1" and row.get("number") is None and row.get("paperId")=="norcet-mains-new-year-2027-special" and row.get("path")=="Mock-Tests/norcet-mains-new-year-2027-special-v1.json"):
            return row["paperId"]
        pattern=(r"Mock-Tests/norcet-mains-(\d{3})-v1\.json" if profile=="norcet-mains-practice" and row.get("format")=="nursing-json-v1" else
                 r"Mock-Tests/NORCET-Mains-Test-Series-(\d{3})-160(?:-v(?:[2-9]|[1-9]\d))?\.md"
                 if profile=="norcet-mains-practice" else
                 r"Mock-Tests/NORCET-12-Staff-Nurse-Test-Series-(\d{3})-100\.md"
                 if profile=="norcet-prelims-practice" else None)
        match=re.fullmatch(pattern,row["path"]) if pattern else None
        if not match or type(row["number"]) is not int or not 1<=row["number"]<=100 or int(match.group(1))!=row["number"]:
            raise ValueError("Invalid active NORCET mock identity")
        return ("mock-" if profile=="norcet-mains-practice" else "prelims-mock-")+str(row["number"]).zfill(3)
    papers={stable_paper_id(row):row for row in active}
    assert len(papers)==len(active), "Duplicate active NORCET mock identity"
    first_mains_href="./norcet/mock-tests/"+stable_paper_id(mains[0])+"/"
    records=[]
    for row in active:
        profile=series["profiles"][row["profile"]]
        assert row["slots"]==row["scoreable"]==profile["questions"]
        if row.get("format")=="nursing-json-v1":
            import hashlib
            digest=row.get("payloadDigest")
            assert isinstance(digest,str) and re.fullmatch(r"[a-f0-9]{64}",digest)
            payload=site/"master-json-data"/(digest+".json")
            assert payload.is_file() and not payload.is_symlink()
            raw=payload.read_bytes()
            assert len(raw)==row.get("payloadBytes") and hashlib.sha256(raw).hexdigest()==digest
        else:
            assert (site/"source-cache"/row["path"]).is_file()
        href="./norcet/mock-tests/"+stable_paper_id(row)+"/"
        records.append(f'<li class="public-study-card"><a href="{e(href)}"><strong>{e(row["title"])}</strong><span>{row["slots"]} questions · {profile["minutes"]} minutes</span></a></li>')
    canonical=ORIGIN+"/norcet/mock-tests/"
    assert canonical in locations
    # The canonical landing is the real master-series shell, not a parallel UI.
    # A relative base preserves the GitHub Pages project-prefix deployment too.
    shell=(site/"master-series.html").read_text(encoding="utf-8")
    title="Free NORCET 12 Mains Mock Tests (2027) | JustMockAI"
    description="Free NORCET 12 Mains mock tests for 2027 preparation based on the reviewed NORCET-11 pattern. Timed 160-question practice, explanations and saved results."
    fallback=(f'<p>{e(mains_summary)}</p><p><a class="policy-navlink" href="{e(first_mains_href)}">Open Full Mock Test</a></p>'
              '<noscript><p>Enable JavaScript to see current, upcoming and past practice windows before starting. Upcoming papers unlock at the published IST start time; past papers remain available.</p></noscript>'
              f'<h2>Published full tests</h2><ul class="public-study-grid">{"".join(records)}</ul>')
    guide=(f'<article id="norcet-native-guide" class="policy-article"><h2>NORCET 12 Mains exam pattern and 2027 preparation</h2>'
           f'<p>{e(mains_summary)} Use these free independent practice papers for 2027 preparation. No account or subscription is required. '
           'The current practice profile is based on the published NORCET-11 Stage II scheme (AIIMS Notice No. 103/2026, 24 July 2026, pages 10–11), not a claim about a future official notice.</p>'
           '<p>Tentative AIIMS calendar: NORCET 12 Stage I on 10 April 2027 and Stage II on 30 April 2027. <a href="https://www.aiimsexams.ac.in/landingpage/key-dates">See the official examination calendar</a> for changes.</p>'
           '<ul><li>160 nursing questions for 160 marks, with four choices per question.</li>'
           '<li>180 minutes in total: four sections of 40 questions, with 45 minutes per section.</li>'
           '<li>Scoring: +1 for a correct answer, minus one-third mark for a wrong answer, and zero for an unattempted question.</li>'
           '<li>Strict practice mode follows the timed section sequence; previous sections close once their time is up. Flexible practice mode is available for revision and is not the official exam format.</li></ul>'
           '<h2>How to use the free mock test series</h2>'
           '<p>Choose an available full test and read the instructions. Set aside three hours for strict Mains practice. After submitting, review your wrong and skipped questions with the answer explanations, revise weak chapters, then try another full paper. Results and study progress are saved on your browser; no login is required.</p>'
           '<p><a href="./nursing/">Open the interactive chapter library</a></p>'
           '<p>JustMockAI is an independent educational practice resource, not AIIMS or an official examination. Check the applicable official AIIMS exam notice for eligibility and current examination rules. '
           '<a href="https://www.aiimsexams.ac.in/">AIIMS examination portal</a> · <a href="./editorial.html">Editorial policy</a> · <a href="./contact.html">Report a correction</a></p></article>')
    def replace_shell(html,before,after):
        if html.count(before)!=1:
            raise ValueError("Shared master-series shell changed: "+before[:60])
        return html.replace(before,after,1)
    mock_page=replace_shell(shell,'<head>','<head><base href="../../">')
    mock_page=replace_shell(mock_page,'<title>NORCET mock test series · JustMockAI</title>',f'<title>{e(title)}</title><meta name="description" content="{e(description)}">')
    mock_page=replace_shell(mock_page,'<meta name="robots" content="noindex, follow">','')
    mock_page=replace_shell(mock_page,'</head>','<link rel="stylesheet" href="./public-study.css?v=2-native-ssc-workspace"></head>')
    mock_page=replace_shell(mock_page,'class="master-series-page"','class="master-series-page public-study-page norcet-native-page"')
    mock_page=replace_shell(mock_page,'href="#main"','href="./norcet/mock-tests/#main"')
    if mock_page.count('id="master-series-nav" href="./norcet/mock-tests/"')!=1:
        raise ValueError("Shared master-series navigation must use the native catalog")
    mock_page=replace_shell(mock_page,'<h1>NORCET mock test series</h1>','<h1>Free NORCET 12 Mains Mock Tests</h1>')
    mock_page=replace_shell(mock_page,'<section id="catalog" aria-label="Mock series"></section>',f'<section id="catalog" aria-label="Mock series">{fallback}</section>')
    mock_page=replace_shell(mock_page,'</main>',guide+'</main>')
    template=OverviewParser();template.feed(shell)
    parsed=OverviewParser();parsed.feed(mock_page)
    assert parsed.headings==1 and parsed.canonicals==[canonical] and parsed.description==[description] and parsed.scripts==template.scripts>0
    # Each stable paper route uses the same runner and selects a current
    # released record. Launch aliases are intentionally noindex; only the
    # meaningful catalog page appears in the public sitemap.
    native=site/"norcet"/"mock-tests"
    marker=".generated-norcet-mock-landings"
    if native.is_symlink():
        raise ValueError("Unsafe NORCET mock output")
    if native.exists() and not (native/marker).is_file():
        if set(p.name for p in native.iterdir())!={"index.html"} or not (native/"index.html").is_file() or (native/"index.html").is_symlink():
            raise ValueError("Refusing to replace non-generated NORCET mock output")
        previous=OverviewParser();previous.feed((native/"index.html").read_text(encoding="utf-8"))
        if previous.canonicals!=[canonical]:
            raise ValueError("Unexpected legacy NORCET mock canonical")
    if native.exists() and any(p.is_symlink() for p in native.rglob("*")):
        raise ValueError("Unsafe NORCET generated output")
    native.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".norcet-landings-",dir=site) as temp:
        stage=Path(temp)/"mock-tests";stage.mkdir()
        (stage/marker).write_text("Generated by build-chapter-landings.py\n",encoding="utf-8")
        (stage/"index.html").write_text(mock_page,encoding="utf-8")
        for paper_id,row in papers.items():
            paper_route="./norcet/mock-tests/"+paper_id+"/"
            # Keep the same visible guide and shared engine, but do not
            # present a second indexable catalog for each selected paper.
            paper_page=replace_shell(mock_page,'<base href="../../">','<base href="../../../">')
            paper_page=replace_shell(paper_page,'href="./norcet/mock-tests/#main"','href="'+paper_route+'#main"')
            paper_page=replace_shell(paper_page,f'<title>{e(title)}</title>',f'<title>{e(row["title"])} | JustMockAI</title><meta name="robots" content="noindex, follow">')
            selected_fallback=(f'<p>{e(row["title"])} · {row["slots"]} questions. Enable JavaScript to see the release status and open eligible practice or saved attempts.</p>'
                               '<p><a href="./norcet/mock-tests/">Browse all published full mock tests</a></p>')
            paper_page=replace_shell(paper_page,f'<section id="catalog" aria-label="Mock series">{fallback}</section>',f'<section id="catalog" aria-label="Mock series">{selected_fallback}</section>')
            pp=OverviewParser();pp.feed(paper_page)
            assert pp.headings==1 and pp.canonicals==[canonical] and pp.scripts==template.scripts
            target=stage/paper_id;target.mkdir()
            (target/"index.html").write_text(paper_page,encoding="utf-8")
            result_route=paper_route+"result/"
            result_page=replace_shell(paper_page,'<base href="../../../">','<base href="../../../../">')
            result_page=replace_shell(result_page,'href="'+paper_route+'#main"','href="'+result_route+'#main"')
            result_page=replace_shell(result_page,f'<title>{e(row["title"])} | JustMockAI</title>',f'<title>{e(row["title"])} result | JustMockAI</title>')
            result_fallback='<p>Enable JavaScript to view an existing completed result saved on this device. No test starts on this page.</p><p><a href="./norcet/mock-tests/">Back to Mock Series</a></p>'
            result_page=replace_shell(result_page,selected_fallback,result_fallback)
            rp=OverviewParser();rp.feed(result_page)
            assert rp.headings==1 and rp.canonicals==[canonical] and rp.scripts==template.scripts
            (target/"result").mkdir()
            (target/"result"/"index.html").write_text(result_page,encoding="utf-8")
        if native.exists():
            shutil.rmtree(native)
        stage.rename(native)
    assert all((native/ident/"index.html").is_file() and (native/ident/"result"/"index.html").is_file() for ident in papers)

    canonical_seen = set()
    with tempfile.TemporaryDirectory(prefix="chapter-landings-", dir=site) as tmp:
        stage = Path(tmp) / "nursing"
        stage.mkdir()
        (stage/MARKER).write_text("Generated by build-chapter-landings.py\n", encoding="utf-8")
        # The clean library is the same workspace with a static chapter fallback.
        # Keep the former directory source and every learner identity unchanged.
        library_canonical = ORIGIN + "/nursing/"
        library_title = "Nursing Chapter Library | Free NORCET & Staff Nurse Practice | JustMockAI"
        library_description = "Browse all 36 nursing chapters for NORCET and Staff Nurse preparation, with free topic MCQs, chapter mock tests, theory guides and revision resources."
        library = (site/"index.html").read_text(encoding="utf-8")
        template = OverviewParser(); template.feed(library)
        library = library.replace('<html lang="en">','<html lang="en" data-initial-page="inner">',1)
        library = library.replace("<head>",'<head><base href="../"><link rel="canonical" href="'+e(library_canonical)+'">',1)
        library = re.sub(r"<title>[^<]*</title>",lambda _: "<title>"+e(library_title)+"</title>",library,count=1)
        library = re.sub(r'<meta name="description" content="[^"]*">',lambda _: '<meta name="description" content="'+e(library_description)+'">',library,count=1)
        library = library.replace('href="#main"','href="./nursing/#main"',1)
        library = library.replace('<section id="home">','<section id="home" hidden>',1)
        library = library.replace('<section id="library" class="library compact-library" hidden>','<section id="library" class="library compact-library">',1)
        library = re.sub(r'<h1(.*?)>(.*?)</h1>',r'<h2\1>\2</h2>',library,flags=re.S)
        library = library.replace('<div class="library-toolbar"><h2>Chapters</h2>','<div class="library-toolbar"><h1>Nursing chapter library</h1>',1)
        links = ''.join('<div class="chapter-card"><a class="chapter" href="./nursing/'+slug(ch["id"])+'/"><div><strong>'+e(ch["name"])+'</strong></div></a></div>' for ch in chapters)
        library = library.replace('<div id="chapters" class="cards"></div>','<div id="chapters" class="cards"><div class="chapter-grid">'+links+'</div></div>',1)
        library = library.replace('Loading chapter library…',str(len(chapters))+' chapters',1)
        library = library.replace('id="chapter-total">—','id="chapter-total">'+str(len(chapters)),1)
        library = library.replace('href="./norcet/mock-tests/" hidden>Full NORCET Mains mock series ›','href="./norcet/mock-tests/">Free NORCET full mock tests',1)
        library = library.replace('</head>','<noscript><style>#library-overview,#library-search-toggle,#library-panel-toggle,#library-filters{display:none!important}</style></noscript></head>',1)
        proof = OverviewParser(); proof.feed(library)
        if proof.headings != 1 or proof.scripts != template.scripts or proof.canonicals != [library_canonical] or proof.description != [library_description] or not wanted.issubset(set(proof.links)):
            raise ValueError("Native library shared shell or chapter fallback mismatch")
        (stage/"index.html").write_text(library,encoding="utf-8")
        for chapter in chapters:
            ident, name = chapter["id"], chapter["name"]
            intro, revision = GUIDES[ident]
            canonical = ORIGIN + "/nursing/" + slug(ident) + "/"
            description = f"{name} revision for NORCET and Staff Nurse preparation. " + intro.split(". ")[0] + "."
            overview = "Chapters/" + ident + "/README.md"
            video_ids = {v["id"] for v in metrics["videoCatalog"].get(ident, []) if v["kind"] == "theory"}
            theory_path = "Chapters/" + ident + "/Concepts/"
            theory = ""
            if exists(theory_path):
                text = f"{len(video_ids)} linked theory videos. " if video_ids else ""
                theory = "<h2>Theory and revision</h2><p>" + text + "Start with the available learning resources and make short revision notes.</p><p>" + doc_link(theory_path, "Browse theory and revision resources") + "</p>"
            study = section(chapter, "Practice MCQs", ("mcq","imported","embedded"), "MCQs", "practice collections")
            mocks = section(chapter, "Chapter mock tests", ("mock",), "Mock-Tests", "mock tests")
            pyq = section(chapter, "Previous-year question practice", ("pyq",), "Previous-Year-Questions", "collections")
            if pyq:
                pyq += '<p>Reported previous-year practice is labelled according to its evidence; not every item is an authenticated official paper.</p>'
            if not any((theory, study, mocks, pyq)):
                raise ValueError("No meaningful chapter resources: " + ident)
            html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(name)} | Nursing MCQs &amp; Revision | JustMockAI</title>
<meta name="description" content="{e(description)}"><link rel="canonical" href="{e(canonical)}">
<link rel="icon" href="../../favicon.svg?v=3-justmockai"><link rel="stylesheet" href="../../studio.css?v=3-studio-compact-justmockai"><link rel="stylesheet" href="../../community-footer.css?v=1-justmockai"><link rel="stylesheet" href="../../public-study.css?v=1">
<link rel="stylesheet" href="../../brand.css?v=2-violet-justmockai"></head><body class="policy-page public-study-page"><header class="policy-header"><div><a class="policy-brand" href="../../?exam=nursing"><img src="../../favicon.svg?v=3-justmockai" width="32" height="32" alt=""><span>JustMock<span class="brand-accent">AI</span></span><span class="policy-brand-context">Nursing</span></a><a class="policy-navlink" href="../../nursing/">Study library</a></div></header>
<main class="policy-main"><article class="policy-article">
<nav aria-label="Breadcrumb"><a href="../../?exam=nursing">Nursing</a> / <a href="../../nursing/">Study library</a> / {e(name)}</nav>
<h1>{e(name)}</h1><p>{e(intro)}</p>
<p>{doc_link(overview, "Open interactive chapter")}</p>
{editorial_example(chapter)}{theory}{study}{mocks}{pyq}
<h2>How to revise this chapter</h2><p>{e(revision)}</p><p>Review the explanation after each answer. Revisit mistakes before moving on to timed practice. The interactive study workspace retains your existing study progress on this browser.</p>
<p><a href="../../norcet/mock-tests/">Free NORCET full mock tests</a> · <a href="../../nursing/">All chapters</a></p>
<p>Independent educational study resource, not an official examination or clinical care service. <a href="../../editorial.html">Editorial policy</a> · <a href="../../contact.html">Report a question or source concern</a>.</p>
</article></main>{footer}</body></html>
"""
            p = OverviewParser()
            p.feed(html)
            if p.headings != 1 or p.canonicals != [canonical] or canonical in canonical_seen or p.description != [description] or p.scripts:
                raise ValueError("Invalid static HTML landing metadata: " + ident)
            canonical_seen.add(canonical)
            for href in p.links:
                url = urlsplit(href)
                if url.netloc:
                    if url.scheme != "https":
                        raise ValueError("Unsafe external link")
                    continue
                if url.query:
                    params = parse_qs(url.query)
                    if "doc" in params and not exists(params["doc"][0]):
                        raise ValueError("Invalid interactive link: " + href)
                if url.path and url.path != "../../":
                    if not url.path.startswith("../../"):
                        raise ValueError("Invalid static link: " + href)
                    relative = url.path[6:]
                    if relative=="nursing/":
                        if ORIGIN+"/nursing/" not in locations or not (stage/"index.html").is_file():
                            raise ValueError("Missing native Nursing library target")
                        continue
                    # Reader aliases are generated immediately after these guides.
                    if '/'+relative in planned_native:
                        if not exists(planned_native['/'+relative]):
                            raise ValueError('Unpublished reader destination: '+href)
                        continue
                    target = (site / relative).resolve()
                    if not target.is_relative_to(site.resolve()):
                        raise ValueError("Invalid static link: " + href)
                    if url.path.endswith("/"):
                        # Directory-style native targets must be real allowlisted
                        # sitemap routes, with a generated index file already present.
                        if ORIGIN + "/" + relative not in locations:
                            raise ValueError("Invalid static link: " + href)
                        target = (target / "index.html").resolve()
                    if not target.is_relative_to(site.resolve()) or not target.is_file():
                        raise ValueError("Invalid static link: " + href)
            # Every canonical chapter uses the same reviewed shared shell. Keep source identity and
            # every existing alias exactly as before. Static guide is a visible
            # optional resource panel in the very same reader, not another UI.
            shell = (site/"index.html").read_text(encoding="utf-8")
            template = OverviewParser()
            template.feed(shell)
            if shell.count('<section id="reader" hidden>') != 1 or shell.count('<article id="content" class="study-ui"></article>') != 1:
                raise ValueError("Changed shared chapter reader shell")
            binding = ('<head><base href="../../"><meta name="nursing-native-source" content="'+e(overview)+'">'
                       '<link rel="canonical" href="'+e(canonical)+'">')
            shell = shell.replace("<head>", binding, 1)
            shell = re.sub(r"<title>[^<]*</title>", lambda _: "<title>"+e(name)+" | Nursing MCQs &amp; Revision | JustMockAI</title>", shell, count=1)
            shell = re.sub(r'<meta name="description" content="[^"]*">', lambda _: '<meta name="description" content="'+e(description)+'">', shell, count=1)
            shell = shell.replace('href="#main"', 'href="./nursing/'+slug(ident)+'/#main"', 1)
            shell = shell.replace('<section id="home">','<section id="home" hidden>',1)
            shell = shell.replace('<section id="reader" hidden>','<section id="reader">',1)
            # One real chapter heading in initial HTML; other surfaces stay
            # hidden, intact and never render on the bound reader route.
            shell = re.sub(r'<h1(?! id="reader-title")(.*?)>(.*?)</h1>', r'<h2\1>\2</h2>', shell, flags=re.S)
            shell = shell.replace('<h1 id="reader-title">Chapter resources</h1>', '<h1 id="reader-title">'+e(name)+'</h1>', 1)
            item = examples.get(ident)
            reference = ""
            if item:
                reference = '<p>Reviewed example source: <a href="'+e(item["url"])+'">'+e(item["source"])+'</a> · '+doc_link(item["path"], "Practise the original question bank")+'.</p><small>Source checked '+e(example_catalog["sourceChecked"])+'; not a clinician certification.</small>'
            guide = ('<p id="chapter-guide-intro">'+e(intro)+'</p><details id="chapter-source-guide" class="study-panel"><summary>Chapter guide and reference links</summary><div class="study-panel-body">'
                     +theory+study+mocks+pyq+'<h2>How to revise this chapter</h2><p>'+e(revision)+'</p>'
                     '<p>Review the explanation after each answer, revisit mistakes and use timed practice.</p>'+reference+
                     '<p>Independent educational study resource, not an official examination or clinical care service.</p></div></details>'
                     '<p><a href="../../norcet/mock-tests/">Free NORCET full mock tests</a></p>')
            # The old guide used depth-relative links. The shared shell has
            # a root-relative base, so convert only the validated guide links.
            guide = guide.replace('href="../../','href="./')
            shell = shell.replace('<article id="content" class="study-ui"></article>', '<article id="content" class="study-ui"></article>'+guide,1)
            shell = shell.replace('Loading study material…', 'Study material loads here. Enable JavaScript to use interactive practice.',1)
            proof = OverviewParser(); proof.feed(shell)
            if proof.headings != 1 or proof.scripts != template.scripts or proof.canonicals != [canonical] or proof.description != [description]:
                raise ValueError("Canonical overview shared-shell metadata mismatch")
            html = shell
            out = stage / slug(ident)
            out.mkdir()
            (out/"index.html").write_text(html, encoding="utf-8")
        if len(canonical_seen) != len(ids):
            raise ValueError("Unexpected static chapter count")
        if destination.exists():
            shutil.rmtree(destination)
        stage.rename(destination)
    print(f"STATIC CHAPTER LANDINGS: {len(ids)} distinct native HTML pages; {len(examples)} source-checked excerpts; {len(active)} active native mock links", flush=True)


if __name__ == "__main__":
    build(Path(__file__).resolve().parent)
