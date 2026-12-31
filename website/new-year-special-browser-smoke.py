"""Offline synthetic catalog smoke of actual practice-schedule.js and CSS.
No real admissions, data writes, active attempt simulation, or website deployment.
Full native exam reader/resume/score checks require the real reviewed papers and
Nursing JSON / SSC bilingual adapters, and remain a mandatory release gate.
"""
import json, os, re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
ROWS=[
 ("norcet-mains-practice","norcet-mains-new-year-2027-special","nursing",160,180,160),
 ("cgl-2026-tier1","cgl-2026-tier1-mock-14","ssc",100,60,200),
 ("chsl-2026-tier1","chsl-2026-tier1-mock-08","ssc",100,60,200),
 ("mts-2025-cbe","mts-2025-cbe-new-year-2027","ssc",90,90,270),
 ("cpo-2026-paper1","cpo-2026-paper1-new-year-2027","ssc",100,60,100)
]
release={"eventId":"new-year-special-2027","start":"2027-01-01T11:00:00+05:30","end":"2027-01-06T11:00:00+05:30",
 "approvedAt":"2027-01-01T03:00:00Z","verifiedAt":"2027-01-01T04:00:00Z","integrationCommit":"a"*40,"admissions":[]}
for group,id,family,questions,minutes,marks in ROWS:
 route=f"/{'norcet' if family=='nursing' else 'ssc'}/mock-tests/{id}/"
 release["admissions"].append(dict(group=group,id=id,route=route,resultRoute=route+"result/",questions=questions,minutes=minutes,marks=marks,
 manifestSha256="b"*64,paperSha256="c"*64,reviewCommit="d"*40,reviewed=True,nativeVerified=True,languageVerified=True,scoringVerified=True,releaseVerified=True))
runtime=(ROOT/"practice-schedule.js").read_text()
source,count=re.subn(r"(?m)^\s*const SPECIAL_RELEASE=(?:null|\{[^\n]*\});\s*$"," const SPECIAL_RELEASE=null;\n",runtime)
assert count==1,"Exact single schedule literal required; browser fixture remains in-memory only"
active=source.replace("const SPECIAL_RELEASE=null;","const SPECIAL_RELEASE="+json.dumps(release,separators=(",",":"))+";")
css=(ROOT/"practice-schedule.css").read_text()
harness="""([group,special,start])=>{
 const C=window.SarkariPePracticeSchedule;window.testNow=start;
 Date.now=()=>window.testNow;
 const cards=[...(C.groups[group]||[]).map(id=>({id,group})),{id:special,group}];
 const main=document.querySelector('main');let stop=null;
 function draw(){
  stop?.();main.replaceChildren();
  const sections=C.partition(cards,r=>[r.group,r.id]);
  for(const phase of ['live','upcoming','past']){
   const region=document.createElement('section');region.dataset.section=phase;region.className='practice-schedule-section';
   const title=document.createElement('h2');title.textContent=phase;region.append(title);
   for(const {record,slot} of sections[phase]){
    const a=document.createElement('article');a.dataset.mock=record.id;
    const h=document.createElement('h3');h.textContent=record.id;a.append(h,C.badge(document,record.group,record.id));
    const b=document.createElement('button');b.textContent='Start mock';b.disabled=!C.canStart(record.group,record.id);a.append(b);region.append(a);
   }
   main.append(region);
  }
  stop=C.watch(main,draw);
 }
 draw();window.drawFixture=draw;window.C=C;
}"""
def run():
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE"),headless=True,args=["--no-sandbox"])
  for width in (360,1280):
   page=browser.new_page(viewport={"width":width,"height":850})
   for branch in (source,active):
    for group,special,*_ in ROWS:
     page.set_content("<style>"+css+"body{margin:12px;font:16px sans-serif}article{min-width:0;border:1px solid #ddd;padding:10px}h3{overflow-wrap:anywhere}button{min-height:44px}main{max-width:100%}</style><main></main>")
     page.add_script_tag(content=branch)
     t=page.evaluate("Date.parse('2027-01-01T11:00:00+05:30')")
     page.evaluate(harness,[group,special,t-1000])
     special_card=page.locator(f"[data-mock='{special}']")
     if branch==source:
      assert special_card.count()==0
      assert page.evaluate("([g,id])=>!C.canStart(g,id)",[group,special])
     else:
      assert special_card.count()==1
      assert special_card.locator("button").is_disabled()
      assert special_card.locator("[data-practice-countdown]").inner_text().startswith("Starts in")
      assert special_card.locator(".practice-special-label").inner_text()=="New Year Special 2027"
      assert special_card.locator(".practice-lock-icon").count()==1
      page.evaluate("(n)=>window.testNow=n",t)
      page.wait_for_selector(f"[data-section='live'] [data-mock='{special}']")
      assert special_card.locator("button").is_enabled()
      assert special_card.locator("[data-practice-countdown]").inner_text().startswith("Ends in 5d")
      assert "6 Jan 2027" in special_card.locator("[data-practice-phase]").inner_text()
      assert page.locator("[data-section='live'] article").count()==(1 if group=="cpo-2026-paper1" else 2)
      # Re-rendering the catalog while in live phase retains same IDs and gate.
      page.evaluate("()=>drawFixture()")
      assert special_card.locator("button").is_enabled()
      page.evaluate("(n)=>window.testNow=n",t+5*86400000)
      page.wait_for_selector(f"[data-section='past'] [data-mock='{special}']")
      assert special_card.locator("button").is_enabled()
      assert special_card.locator("[data-practice-phase]").inner_text().startswith("New Year Special")
     assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
   page.close()
  browser.close()
 print("Actual schedule badge/phase/watch synthetic browser fixture: 5 series × held/active × 360/1280px passed")
if __name__=="__main__":run()
