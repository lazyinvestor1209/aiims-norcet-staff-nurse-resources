#!/usr/bin/env python3
"""Create Railway native private-indexing shells from the same interactive application."""
import json
import re
import shutil
from html import escape
from pathlib import Path
SITE=Path(__file__).resolve().parent
ROOT="https://www.justmockai.com"
PATTERN=re.compile(r"rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])")
def pages(site):
    manifest=json.loads((site/"railway-manifest.json").read_text(encoding="utf-8"))
    papers=manifest["mocks"]
    if manifest.get("schema")!=1 or manifest.get("exam")!="railway" or not papers or not all(PATTERN.fullmatch(m["id"]) for m in papers) or len({m["id"] for m in papers})!=len(papers):
        raise ValueError("Invalid Railway native route inventory")
    shell=(site/"exams.html").read_text(encoding="utf-8")
    destination=site/"railway"
    if destination.exists():
        if destination.is_symlink() or not destination.is_dir(): raise ValueError("Unsafe Railway generated directory")
        shutil.rmtree(destination)
    entries=[("railway/index.html","RRB Group D preparation","/railway/",None,False),
             ("railway/mock-tests/index.html","RRB Group D mock tests","/railway/mock-tests/",None,False),
             ("railway/mock-tests/saved/index.html","Saved Railway practice","/railway/mock-tests/",None,True)]
    for m in papers:
        prefix="railway/mock-tests/"+m["id"]+"/"
        entries.extend([(prefix+"index.html",m["title"],"/railway/mock-tests/",m["id"],False),
                        (prefix+"result/index.html","Saved Railway mock result","/railway/mock-tests/",m["id"],True)])
    for path,title,canonical,paper,result in entries:
        dest=site/path
        tags='<base href="'+"../"*(len(Path(path).parts)-1)+'"><meta name="robots" content="noindex, follow"><link rel="canonical" href="'+ROOT+canonical+'">'
        if paper: tags+='<meta name="railway-native-paper" content="'+paper+'">'
        page=shell.replace("<head>","<head>"+tags,1)
        page=re.sub(r"<title>.*?</title>","<title>"+escape(title)+" | JustMockAI</title>",page,count=1)
        page=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="Free independent RRB Group D practice using the prior CEN 09/2025 pattern.">',page,count=1)
        body="<h1>"+escape(title)+"</h1>"
        if result:
            body+="<p>This saved result is stored in your own browser. Open your saved test history to see local results.</p>"
        else:
            body+="<p>Free independent 2027 preparation using the prior CEN 09/2025 Level 1 CBT pattern: 100 questions, 90 minutes, +1 correct, −1/3 incorrect. English and Hindi practice. Check the latest official rules for your exam and eligible time accommodations.</p>"
            body+='<p><a href="https://wcr.indianrailways.gov.in/wcr-view/HQ/Head%20Quarter/1770725910987-Eng.pdf#page=28">Earlier official notice, section 14.1</a></p>'
            if not paper:
                body+="<ul>"+"".join('<li><a href="./railway/mock-tests/'+m["id"]+'/">'+escape(m["title"])+"</a></li>" for m in papers)+"</ul>"
        body+='<p><a href="./railway/mock-tests/">Railway mock series</a> · <a href="./exams.html?exam=all">All exams</a></p>'
        page,count=re.subn(r'<main id="exam-main">.*?</main>',lambda _: '<main id="exam-main">'+body+'</main>',page,count=1,flags=re.S)
        if count!=1: raise ValueError("Missing Railway shared main")
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(page,encoding="utf-8")
if __name__=="__main__":pages(SITE)
