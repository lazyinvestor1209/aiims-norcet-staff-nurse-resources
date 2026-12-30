"""Generate real native Railway HTML pages from the verified structured bank."""
from pathlib import Path
from html import escape
import json, re, shutil, tempfile

def build(site):
    site=Path(site)
    data=json.loads((site/"railway-catalog.json").read_text(encoding="utf-8"))
    if data.get("exam")!="railway" or data.get("questionCount")!=100*len(data.get("mocks",[])) or not data["mocks"]:
        raise ValueError("Invalid reviewed Railway catalog")
    shell=(site/"exams.html").read_text(encoding="utf-8")
    origin="https://www.justmockai.com"
    notice="https://www.rrbcdg.gov.in/uploads/2025/09-LVL1/092025-CEN.pdf#page=28"
    pages={}
    def page(path,prefix,title,desc,heading,body,private=False):
        route="/railway/"+path.removesuffix("index.html")
        canonical="/railway/mock-tests/" if private else route
        html=re.sub(r"<title>[^<]*</title>",lambda _:f"<title>{escape(title)}</title>",shell,count=1)
        html=re.sub(r'<meta name="description" content="[^"]*">',lambda _:f'<meta name="description" content="{escape(desc,quote=True)}">',html,count=1)
        # Registry boot runs synchronously in the shared shell. Declare canonical
        # and private robots before it runs, so metadata is updated rather than
        # duplicated when the rest of the parser reaches the end of head.
        metadata=f'<link rel="canonical" href="{origin+canonical}">'+('<meta name="robots" content="noindex, follow">' if private else '')
        html=html.replace("<head>",f'<head><base href="{prefix}">'+metadata,1)
        html=html.replace("</head>",'<link rel="stylesheet" href="./public-study.css?v=2-native-ssc-workspace"></head>',1)
        html=html.replace('class="exam-workspace-page"','class="exam-workspace-page public-study-page railway-native-page"',1)
        html=html.replace('href="#exam-main"',f'href="./{route.lstrip("/")}#exam-main"',1)
        html=html.replace('id="exam-brand-home" href="./exams.html?exam=all"','id="exam-brand-home" href="./railway/"',1)
        html=html.replace('id="exam-brand-context">EXAMS','id="exam-brand-context">RAILWAY',1)
        html=html.replace('id="exam-navigation" aria-label="Main navigation"></nav>','id="exam-navigation" aria-label="Main navigation"><a href="./railway/">Home</a><a href="./railway/mock-tests/">Mock series</a><a href="./exams.html?exam=railway&amp;resume=1">Resume</a></nav>',1)
        content=f'<main id="exam-main"><article class="policy-article"><h1>{escape(heading)}</h1>{body}<p>Independent educational practice; not affiliated with Railway Recruitment Boards. <a href="{notice}">Official prior CEN 09/2025</a> · <a href="./editorial.html">Editorial policy</a> · <a href="./contact.html">Report a correction</a></p></article></main>'
        html,n=re.subn(r'<main id="exam-main">[\s\S]*?</main>',lambda _:content,html,count=1)
        if n!=1 or html.count('rel="canonical"')!=1:raise ValueError("Railway native shell mismatch")
        pages[path]=html
    count=len(data["mocks"])
    common=f'<p>Practise with {count} reviewed original full mock{"s" if count!=1 else ""} ({data["questionCount"]} questions) in English or Hindi. This prepares for 2027 using the latest verified prior detailed CEN 09/2025 pattern, not a claim that CEN 10/2026 is confirmed. Review the current official notice before applying or sitting the exam.</p><h2>CBT pattern used</h2><p>100 questions, 90 minutes overall, +1 correct and −1/3 wrong; unanswered receive zero. Indicative distribution: General Science 25, Maths 25, General Intelligence and Reasoning 30, General Awareness and Current Affairs 20. The official prior notice supports more languages and 120 minutes for eligible scribe candidates; this practice supports English/Hindi and standard time only. PET, document verification and medical stages are not simulated.</p>'
    page("index.html","../","Railway Group D Free Mock Tests for 2027 Preparation | JustMockAI","Prepare for Railway Group D Level 1 with reviewed free bilingual English and Hindi CBT mock tests, detailed explanations and exact practice marking.","Railway Group D exam preparation",common+'<p><a href="./railway/mock-tests/">Browse free Group D mock tests</a> · <a href="./exams.html?exam=all">All exams</a></p>')
    rows=[]
    for m in data["mocks"]:
        match=re.fullmatch(r"rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])",m["id"])
        if not match or m["questions"]!=100:raise ValueError("Unexpected Railway mock identity")
        slug="mock-"+match[1]
        rows.append(f'<li class="public-study-card"><a href="./railway/mock-tests/{slug}/"><strong>{escape(m["title"])}</strong><span>100 questions · 90 minutes · English/Hindi · Free</span></a></li>')
        page(f"mock-tests/{slug}/index.html","../../../",escape(m["title"])+" | JustMockAI","Open a reviewed Railway Group D bilingual CBT practice mock with 100 questions and a single 90-minute timer, exact scoring and explanations.",m["title"],'<p>Choose English or Hindi before starting, then answer the same 100 original questions in either language. JavaScript and browser storage are required to start or resume the timed test. Your answers stay on this device.</p><p><a href="./railway/mock-tests/">Back to available tests</a></p>',private=True)
    page("mock-tests/index.html","../../","Free Railway Group D CBT Mock Tests in English and Hindi | JustMockAI","Take free Railway Group D Level 1 mock tests in English or Hindi, practise the 90-minute CBT pattern with reviewed answers and detailed explanations.","Free Railway Group D mock tests",common+f'<h2>Available full tests</h2><ul class="public-study-grid">{"".join(rows)}</ul><p><a href="./railway/">About this Railway series</a></p>')
    dst=site/"railway"
    if dst.is_symlink() or (dst.exists() and not (dst/".generated").is_file()):raise ValueError("Refusing to overwrite non-generated Railway directory")
    with tempfile.TemporaryDirectory(prefix=".railway-",dir=site) as temp:
        stage=Path(temp)/"railway";stage.mkdir();(stage/".generated").write_text("Generated Railway landings\n")
        for rel,html in pages.items():
            target=stage/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(html,encoding="utf-8")
        if dst.exists():shutil.rmtree(dst)
        stage.rename(dst)
    print("Railway native landings:",len(pages))
if __name__=="__main__":build(Path(__file__).resolve().parent)
