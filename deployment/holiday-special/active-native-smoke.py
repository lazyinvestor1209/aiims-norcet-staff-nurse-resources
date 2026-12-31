#!/usr/bin/env python3
"""Actual reviewed native source browser regression; local ephemeral contexts only."""
from pathlib import Path
import datetime, json, re, os
SITE=Path(__file__).resolve().parents[2]/"website"
literal=re.findall(r"(?m)^\s*const SPECIAL_RELEASE=(null|\{[^\n]*\});\s*$",(SITE/"practice-schedule.js").read_text())
assert len(literal)==1
release=json.loads(literal[0])
if release is None:
    print("Held source: no active special browser run")
    raise SystemExit(0)
START=datetime.datetime.fromisoformat(release["start"])
END=datetime.datetime.fromisoformat(release["end"])
assert END-START==datetime.timedelta(days=5)
def verify_nursing():
 from pathlib import Path
 from functools import partial
 from threading import Thread
 from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
 from playwright.sync_api import sync_playwright, expect
 import json,hashlib,datetime
 site=SITE
 raw=json.loads((site/'study-metrics.json').read_text())
 ident='norcet-mains-new-year-2027-special'
 path='Mock-Tests/'+ident+'-v1.json'
 record=next(r for r in raw['masterSeries']['records'] if r.get('paperId')==ident);assert record['slots']==160 and record['format']=='nursing-json-v1'
 digest=record['payloadDigest'];payload=(site/'master-json-data'/(digest+'.json')).read_bytes();assert hashlib.sha256(payload).hexdigest()==digest=='f660c4339c3e023a28935999e8f60931356b0acda33cdd1cf4634a99d96069cf'
 questions=json.loads(payload)['questions'];correct=questions[0]['answer']
 for route in [site/'norcet/mock-tests'/ident/'index.html',site/'norcet/mock-tests'/ident/'result/index.html']:
  assert route.is_file() and 'noindex' in route.read_text() and 'https://www.justmockai.com/norcet/mock-tests/' in route.read_text()
 def finish(page):
  page.get_by_role('button',name='Submit Test',exact=True).click()
  d=page.locator('dialog.exam-action-dialog[open]');expect(d.get_by_role('heading',name='Submit Test?',exact=True)).to_be_visible();d.get_by_role('button',name='Submit Test',exact=True).click();expect(d.get_by_role('heading',name='Test Completed',exact=True)).to_be_visible(timeout=30000);d.get_by_role('button',name='OK',exact=True).click();expect(page.locator('#results')).to_be_visible(timeout=30000)
 class Handler(SimpleHTTPRequestHandler):
  def log_message(self,*args):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(site)));Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/'
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
   for width in (390,1280):
    with browser.new_context(viewport={'width':width,'height':844},is_mobile=width<600,has_touch=width<600,reduced_motion='reduce') as ctx:
     page=ctx.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
     page.clock.install(time=START-datetime.timedelta(minutes=10))
     page.goto(base+'norcet/mock-tests/');card=page.locator('[data-paper="'+path+'"]');expect(card).to_be_visible(timeout=30000)
     assert 'New Year 2027 Special Mock' in card.inner_text() and 'Locked' in card.inner_text()
     assert card.get_by_role('button',name='Open Mock Test').count()==0
     page.goto(base+'norcet/mock-tests/'+ident+'/');expect(card).to_be_visible(timeout=30000);assert card.get_by_role('button',name='Open Mock Test').count()==0
     page.clock.set_system_time(START+datetime.timedelta(hours=1));page.goto(base+'norcet/mock-tests/');expect(card).to_be_visible(timeout=30000)
     assert card.locator('[data-practice-special="new-year"]').count()==1 and card.locator('[data-practice-phase="live"]').count()==1
     assert page.locator('[data-schedule-section="live"] [data-paper]').count()==2
     assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+2')
     page.clock.set_system_time(END-datetime.timedelta(minutes=1));page.goto(base+'norcet/mock-tests/'+ident+'/');expect(card).to_be_visible(timeout=30000)
     card.get_by_role('button',name='Start Strict Simulation').click();d=page.locator('dialog.exam-instructions');d.get_by_role('button',name='Next',exact=True).click();assert 'New Year 2027 Special Mock' in d.locator('h2').inner_text();d.get_by_role('checkbox',name='I have read and understood the instructions.').check();d.get_by_role('button',name='I am ready to begin').click();expect(page.locator('#exam')).to_be_visible(timeout=30000)
     expect(page.locator('#master-question-heading')).to_have_text(questions[0]['stem']);page.locator('input[name=answer][value='+correct+']').check()
     active='nursing-master-series-v1:active:'+path;state=page.evaluate('k=>JSON.parse(localStorage.getItem(k))',active)
     page.get_by_role('button',name='Save and Leave').click();expect(card.get_by_role('button',name='Resume timed attempt')).to_be_visible(timeout=30000)
     page.clock.set_system_time(END+datetime.timedelta(minutes=1));page.reload();expect(card).to_be_visible(timeout=30000);assert card.locator('[data-practice-phase="past"]').count()==1
     card.get_by_role('button',name='Resume timed attempt').click();expect(page.locator('#exam')).to_be_visible(timeout=30000);assert page.locator('input[name=answer][value='+correct+']').is_checked()
     assert page.evaluate('k=>JSON.parse(localStorage.getItem(k)).id',active)==state['id']
     finish(page);expect(page.locator('#results')).to_contain_text('Score: 1.00 / 160');assert 'New Year 2027 Special Mock' in page.locator('#results').inner_text();assert page.url.endswith('/norcet/mock-tests/'+ident+'/result/')
     page.get_by_role('button',name='Back to Mock Series').click();expect(card).to_be_visible(timeout=30000);assert card.get_by_role('button',name='Open Mock Test').count()==1
     assert not errs,errs;assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+2');print('PASS actual Nursing special native',width,flush=True)
   browser.close()
 finally:server.shutdown();server.server_close()


def verify_ssc():
 from pathlib import Path
 import functools,http.server,json,threading,re,datetime
 from playwright.sync_api import sync_playwright
 base=SITE
 catalog=json.loads((base/'ssc-catalog.json').read_text())
 ids={'cgl-2026-tier1-mock-14':'SSC CGL Tier I','chsl-2026-tier1-mock-08':'SSC CHSL Tier I','mts-2025-cbe-new-year-2027':'SSC MTS CBE','cpo-2026-paper1-new-year-2027':'SSC CPO Paper I'}
 lookup={q['id']:q for q in catalog['questions']}
 mocks={m['id']:m for m in catalog['mocks']}
 assert len(mocks)==27
 class Handler(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*args):pass
 httpd=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(base)))
 thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start()
 url=f'http://127.0.0.1:{httpd.server_port}'
 cases=[]
 def norm(s):return ' '.join(s.split())
 def phase(page,ident):
  return page.locator('[data-ssc-mock="'+ident+'"] [data-practice-phase]').get_attribute('data-practice-phase')
 def clock(page,iso):
  page.clock.install(time=datetime.datetime.fromisoformat(iso))
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE'),headless=True,args=['--no-sandbox'])
   for ident,exam in ids.items():
    m=mocks[ident];q=lookup[m['questionIds'][0]];correct=q['answer'];expected=exam+' · New Year 2027 Special Mock'
    paper='/ssc/mock-tests/'+ident+'/';series='/ssc/mock-tests/'+m['profileId']+'/'
    for width,height,mode in [(1280,800,'strict'),(390,844,'flexible')]:
     context=browser.new_context(viewport={'width':width,'height':height},is_mobile=width<500,has_touch=width<500)
     page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
     page.clock.install(time=START-datetime.timedelta(minutes=10))
     page.goto(url+series);card=page.locator('[data-ssc-mock="'+ident+'"]');card.wait_for(timeout=30000)
     assert phase(page,ident)=='upcoming', ident
     assert expected in card.inner_text() and 'Locked' in card.inner_text()
     assert card.get_by_role('link',name='Open Mock Test').count()==0
     page.goto(url+paper);start=page.get_by_role('button',name='Open Mock Test');start.wait_for(timeout=30000)
     assert start.is_disabled(), ident
     assert page.locator('meta[name="robots"]').count()>0 and page.locator('meta[name="robots"]').evaluate_all("els=>els.every(e=>e.content.includes('noindex'))")
     # Activate on a controlled future test clock only. Normal 48h schedule remains unchanged.
     page.clock.set_system_time(START+datetime.timedelta(hours=1))
     page.goto(url+series);card.wait_for(timeout=30000);assert phase(page,ident)=='live'
     assert card.locator('[data-practice-special="new-year"]').count()==1
     actual_normal=page.locator('[data-schedule-section="live"] [data-ssc-mock]').count()-1
     cal_normal=page.evaluate("(group)=>{const c=SarkariPePracticeSchedule;return (c.groups[group]||[]).filter(id=>c.state(group,id).phase==='live').length}",m['profileId'])
     assert actual_normal==cal_normal,(ident,actual_normal,cal_normal)
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(ident,width,'list overflow')
     # Begin near the end, then save and resume the same actual attempt after the five-day contest ends.
     page.clock.set_system_time(END-datetime.timedelta(minutes=1))
     page.goto(url+paper);start.wait_for(timeout=30000);assert start.is_enabled()
     start.click();page.get_by_role('button',name='Next',exact=True).click()
     if mode=='flexible':page.locator('input[name="exam-instructions-mode"][value="flexible"]').check()
     assert expected in page.locator('dialog.exam-instructions h2').inner_text()
     page.locator('dialog.exam-instructions input[type=checkbox]').check()
     ready=page.get_by_role('button',name='I am ready to begin');assert ready.is_disabled()
     page.locator('#exam-instructions-language').select_option('hi');assert ready.is_enabled();ready.click()
     stem=page.locator('.ssc-mock-stem');stem.wait_for(timeout=30000)
     option=page.locator('input[name=ssc-mock-choice][value="'+str(correct)+'"]')
     def resume_after_expiry():
      current=page.evaluate("(id)=>JSON.parse(localStorage.getItem('sarkaripe-exam:ssc:attempts:v1')).find(a=>a.mockId===id&&a.completedAt===null)",ident)
      assert current and current['answers'][q['id']]==correct and current['mode']==mode
      page.get_by_role('button',name='Save and Leave').click();card.wait_for(timeout=30000)
      page.clock.set_system_time(END+datetime.timedelta(minutes=1))
      page.goto(url+series);card.wait_for(timeout=30000);assert phase(page,ident)=='past'
      page.goto(url+paper);resume=page.get_by_role('link',name='Resume Saved Test');resume.wait_for(timeout=30000);resume.click()
      stem.wait_for(timeout=30000);assert option.is_checked()
      restored=page.evaluate("(id)=>JSON.parse(localStorage.getItem('sarkaripe-exam:ssc:attempts:v1')).find(a=>a.mockId===id&&a.completedAt===null)",ident)
      assert restored['id']==current['id'] and restored['answers']==current['answers'] and restored['mode']==mode
     if 'localization' not in q:
      assert norm(q['text'])==norm(stem.inner_text()) and page.locator('.ssc-language-only').is_visible(),(ident,'English-only section')
      assert page.locator('[data-ssc-question-language]').count()==0
      option.check();page.reload();stem.wait_for(timeout=30000);assert option.is_checked() and norm(q['text'])==norm(stem.inner_text())
      resume_after_expiry();assert norm(q['text'])==norm(stem.inner_text())
      # CHSL starts with the English-only section. Verify the next eligible question according to its real timing/navigation.
      if mode=='strict':page.clock.fast_forward(15*60*1000+1000)
      else:
       target=page.locator('[data-question-index="25"]')
       if not target.is_visible():page.locator('summary').filter(has_text='Question navigator').click()
       target.click()
      q2=lookup[m['questionIds'][25]];sel=page.locator('[data-ssc-question-language]');sel.wait_for(timeout=30000)
      assert norm(q2['localization']['hi']['text'])==norm(stem.inner_text())
      sel.select_option('bilingual_en_hi');assert norm(q2['text']) in norm(stem.inner_text()) and norm(q2['localization']['hi']['text']) in norm(stem.inner_text())
      page.reload();stem.wait_for(timeout=30000);assert norm(q2['localization']['hi']['text'])==norm(stem.inner_text())
     else:
      assert norm(q['localization']['hi']['text'])==norm(stem.inner_text()),(ident,'HI stem')
      option.check();sel=page.locator('[data-ssc-question-language]');sel.select_option('bilingual_en_hi')
      assert norm(q['text']) in norm(stem.inner_text()) and norm(q['localization']['hi']['text']) in norm(stem.inner_text()) and option.is_checked()
      page.reload();stem.wait_for(timeout=30000);assert option.is_checked() and norm(q['localization']['hi']['text'])==norm(stem.inner_text())
      resume_after_expiry();assert norm(q['localization']['hi']['text'])==norm(stem.inner_text())
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'),(ident,width,'attempt overflow')
     # Expiry of the contest never invalidates an already-started attempt. Test result while still active.
     page.get_by_role('button',name='Submit Test',exact=True).click();page.locator('dialog.exam-action-dialog').get_by_role('button',name='Submit Test',exact=True).click();page.locator('dialog.exam-action-dialog').get_by_role('button',name='OK',exact=True).click()
     result=page.locator('#ssc-mock-result');result.wait_for(timeout=30000)
     assert expected in result.inner_text() and result.get_attribute('data-right')=='1'
     want=0 if ident.startswith('mts') and mode=='strict' else m['correctMarks']
     assert float(result.get_attribute('data-score'))==want,(ident,mode,result.get_attribute('data-score'),want)
     assert page.url.endswith(paper+'result/'),page.url
     assert result.get_by_role('link',name='Back to Mock Series').get_attribute('href')=='.'+series
     assert page.evaluate('Date.now()')>=int(END.timestamp()*1000)
     page.goto(url+series);card.wait_for(timeout=30000);assert phase(page,ident)=='past'
     assert card.get_by_role('link',name='Open Mock Test').count()==1
     page.goto(url+paper+'result/');result.wait_for(timeout=30000)
     assert expected in result.inner_text() and result.get_attribute('data-right')=='1'
     assert not errors,(ident,errors)
     context.close();cases.append((ident,width,mode,want,actual_normal));print('PASS',cases[-1],flush=True)
   browser.close()
 finally:
  httpd.shutdown();thread.join()
 print('Actual source fixture cases',len(cases))


def verify_railway():
 from pathlib import Path
 import functools,http.server,json,threading
 from playwright.sync_api import sync_playwright
 base=SITE;data=json.loads((base/'railway-catalog.json').read_text());m=data['mocks'][0];byid={q['id']:q for q in data['questions']};q=byid[m['questionIds'][0]];q2=byid[m['questionIds'][1]]
 route='/railway/mock-tests/'+m['id']+'/'
 class Handler(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*args):pass
 httpd=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(base)));thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start();url=f'http://127.0.0.1:{httpd.server_port}'
 try:
  with sync_playwright() as p:
   b=p.chromium.launch(executable_path=os.environ.get('PLAYWRIGHT_CHROMIUM_EXECUTABLE'))
   for width,height in [(1280,800),(390,844)]:
    c=b.new_context(viewport={'width':width,'height':height},is_mobile=width<500,has_touch=width<500);page=c.new_page();err=[];page.on('pageerror',lambda e:err.append(str(e)))
    page.goto(url+route);start=page.get_by_role('button',name='Open Mock Test');start.wait_for(timeout=30000)
    assert start.is_disabled();page.get_by_label('Question language').select_option('hi');assert start.is_enabled();start.click()
    page.get_by_role('button',name='Next',exact=True).click();assert page.locator('#exam-instructions-language').count()==0
    page.locator('dialog.exam-instructions input[type=checkbox]').check();page.get_by_role('button',name='I am ready to begin').click()
    stem=page.locator('.ssc-mock-stem');stem.wait_for();assert stem.inner_text()==q['translations']['hi']['text']
    page.locator('input[name=ssc-mock-choice][value="'+str(q['answer'])+'"]').check();page.get_by_label('Question language').select_option('bilingual_en_hi')
    assert q['text'] in stem.inner_text() and q['translations']['hi']['text'] in stem.inner_text()
    assert page.locator('input[name=ssc-mock-choice][value="'+str(q['answer'])+'"]').is_checked()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    page.get_by_role('button',name='Next Question').click();page.locator('input[name=ssc-mock-choice][value="'+str((q2['answer']+1)%4)+'"]').check()
    page.reload();stem.wait_for(timeout=30000);assert q2['text'] in stem.inner_text()
    page.get_by_role('button',name='Submit Test',exact=True).click();page.locator('dialog.exam-action-dialog').get_by_role('button',name='Submit Test',exact=True).click();page.locator('dialog.exam-action-dialog').get_by_role('button',name='OK',exact=True).click()
    result=page.locator('.ssc-mock-result');result.wait_for(timeout=30000);assert page.url.endswith(route+'result/');assert result.get_attribute('data-right')=='1' and result.get_attribute('data-wrong')=='1';assert abs(float(result.get_attribute('data-score'))-2/3)<1e-9;assert not err,err;print('PASS actual Railway native',width,flush=True);c.close()
   b.close()
 finally:httpd.shutdown();thread.join()


if __name__=="__main__":
    verify_nursing()
    verify_ssc()
    verify_railway()
    print("Actual native reviewed source: 12 cases passed")
