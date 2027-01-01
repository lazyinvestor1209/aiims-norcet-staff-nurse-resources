"""Generate only explicit private Nursing and SSC progress shells; no learner data."""
from pathlib import Path
import json
import re
import shutil
import tempfile

SITE=Path(__file__).resolve().parent
MARKER=".generated-private-progress"
ROUTES={"":"My progress","mocks":"Chapter mock progress","practice":"Practice MCQ progress","previous-year":"Previous-year practice progress","theory":"Theory progress","videos":"Video progress","other":"Other study progress","all-resources":"All chapter checklist"}

def one(s,a,b):
    if s.count(a)!=1:
        raise ValueError("Shared progress shell anchor mismatch")
    return s.replace(a,b,1)

def chapter_ids(site,family):
    source=site/("study-metrics.json" if family=="nursing" else "ssc-catalog.json")
    chapters=json.loads(source.read_text(encoding="utf-8")).get("chapters",[])
    ids=[c.get("id") for c in chapters]
    if not ids or len(ids)>100 or any(not isinstance(i,str) or not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*",i) or len(i)>80 for i in ids):
        raise ValueError("Unexpected progress chapter inventory")
    slugs=[i.lower() for i in ids]
    if len(slugs)!=len(set(slugs)):
        raise ValueError("Duplicate progress chapter route")
    return slugs

def build_family(site,family,routes):
    routes=dict(routes,**{"chapters/"+slug:"Chapter progress" for slug in chapter_ids(site,family)})
    shell=(site/("index.html" if family=="nursing" else "exams.html")).read_text(encoding="utf-8")
    native=site/(family+"-progress")
    if native.is_symlink() or native.exists() and not (native/MARKER).is_file():
        raise ValueError("Unsafe existing private progress directory")
    if native.exists() and any(p.is_symlink() for p in native.rglob("*")):
        raise ValueError("Unsafe progress symlink")
    with tempfile.TemporaryDirectory(prefix=".progress-",dir=site) as work:
        stage=Path(work)/(family+"-progress");stage.mkdir()
        (stage/MARKER).write_text("Private progress shell\n",encoding="utf-8")
        for slug,title in routes.items():
            path="/"+family+"-progress/"+(slug+"/" if slug else "")
            html=one(shell,'<html lang="en">','<html lang="en" data-initial-page="inner">') if family=='nursing' else shell
            html=one(html,"<head>",'<head><base href="'+("../"*(len(slug.split("/"))+1) if slug else "../")+'"><meta name="robots" content="noindex, follow"><link rel="canonical" href="https://www.justmockai.com/'+('?exam=nursing' if family=='nursing' else 'ssc/')+'">')
            html,count=re.subn(r"<title>[^<]*</title>","<title>"+title+" | JustMockAI "+("Nursing" if family=="nursing" else "SSC")+"</title>",html,count=1)
            if count!=1: raise ValueError("Private progress title missing")
            if family=="nursing":
                html=one(html,'href="#main"','href=".'+path+'#main"')
                html=one(html,'<section id="home">','<section id="home" hidden>')
                html=one(html,'<section id="progress-page" hidden>','<section id="progress-page">')
                html=one(html,'<h1>My progress</h1>','<h1>'+title+'</h1>')
                html=one(html,'<div id="progress-list" aria-busy="true"></div>','<div id="progress-list" aria-busy="true"><noscript>Enable JavaScript to view study progress saved on this device.</noscript></div>')
            else:
                html=one(html,'href="#exam-main"','href=".'+path+'#exam-main"')
                html,count=re.subn(r'<main id="exam-main">[\s\S]*?</main>','<main id="exam-main"><h1>'+title+'</h1><p>Enable JavaScript to view study progress saved on this device.</p></main>',html,count=1)
                if count!=1: raise ValueError("SSC private progress fallback missing")
            target=stage/slug;target.mkdir(parents=True,exist_ok=True)
            (target/"index.html").write_text(html,encoding="utf-8")
        if native.exists():shutil.rmtree(native)
        stage.rename(native)
def build(site):
    build_family(site,"nursing",ROUTES)
    build_family(site,"ssc",{"":"My progress","mocks":"Full mock progress","practice":"Practice MCQ progress","previous-year":"Previous-year practice"})
if __name__=="__main__":build(SITE)
