"""Held source-reviewed evergreen clinical lesson; do not use as news.
Fresh authoritative pages must match reviewed clinical anchors. No provider.
Caller may choose this only after recorded fresh news discovery unavailability.
"""
from __future__ import annotations
import datetime as dt, json,re
from hashlib import sha256
from pathlib import Path
from html.parser import HTMLParser
from .network import bounded_get,SourceUnavailable
ROOT=Path(__file__).resolve().parent
SOURCE_ID="nursing.gloves.hand-hygiene.moment2.v1"
IDENTITY="nursing-gloves-hand-hygiene-moment2-v1"
WHO="https://www.who.int/campaigns/world-hand-hygiene-day/2025/frequently-asked-questions"
CDC="https://www.cdc.gov/clean-hands/hcp/clinical-safety/index.html"
TRANSCRIPT_SHA="4e869fdb3838c37ed918b27dec5cb766def46db3fae3f1340cec7171fc0683d2"
FACTS_SHA="98698934e86243788704b8de11e35f32bf27e5cc376597d7f443512b556fd7e7"
SCENE_SHA="f4fd9323321a4cac5630ea4eafbe9720dd4ef8d56047f4fa505687465a94801e"
CAPTION_SHA="2d2a271fb43a9b149bd8d311ec56b75383457c35ecec5475f8dd24368507cc66"
MAX_HTML=2*1024*1024
class CandidateError(RuntimeError):pass
def canonical_sha(x):return sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def manifest():
 m=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
 if m.get("account")!="nursing" or m.get("category")!="nursing_concept" or m.get("source_id")!=SOURCE_ID or m.get("identity")!=IDENTITY or m.get("official_url")!=WHO or m.get("supporting_url")!=CDC or m.get("source_reviewed") is not True or m.get("published_at") is not None or m.get("event_at") is not None or len(m.get("sections",[]))!=5 or " ".join(x["script"] for x in m["sections"])!=m["transcript"] or m["transcript_sha256"]!=TRANSCRIPT_SHA or sha256(m["transcript"].encode()).hexdigest()!=TRANSCRIPT_SHA or m["scene_plan_sha256"]!=SCENE_SHA or canonical_sha(m["sections"])!=SCENE_SHA or m["normalized_content_sha256"]!=FACTS_SHA or canonical_sha(m["facts"])!=FACTS_SHA or m["caption_sha256"]!=CAPTION_SHA or sha256(m["caption"].encode()).hexdigest()!=CAPTION_SHA or m["voice"]["name"]!="Kore":raise CandidateError("GLOVE_MANIFEST_PIN_MISMATCH")
 return m
class Visible(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.hidden=0;self.parts=[]
 def handle_starttag(self,tag,attrs):
  if tag in ("script","style","noscript","template"):self.hidden+=1
 def handle_endtag(self,tag):
  if tag in ("script","style","noscript","template") and self.hidden:self.hidden-=1
 def handle_data(self,text):
  if not self.hidden:self.parts.append(text)
def norm(text):return " ".join(text.casefold().split())
# Short source anchors; verify sequence/context by requiring all per source.
ANCHORS={
WHO:("medical gloves can get contaminated","glove use does not modify","replace the need for hand hygiene","same patient","reuse of gloves"),
CDC:("gloves are not a substitute for hand hygiene","before donning gloves","after removing gloves","soiled body site to a clean body site","before performing an aseptic task","when hands are visibly soiled")}
FRESH_UNAVAILABLE=frozenset("CRPF_"+part+"_"+reason for part in ("LISTING","SOURCE") for reason in ("HTTP_403","HTTP_429","HTTP_500","HTTP_502","HTTP_503","HTTP_504","TLS_UNVERIFIED","TLS_OR_PROTOCOL_INVALID","DNS_TEMPORARY","TIMEOUT","NETWORK_UNAVAILABLE"))
def fetch_html(url):
 try:return bounded_get(url,set(ANCHORS),"text/html",MAX_HTML)
 except SourceUnavailable as e:raise CandidateError("GLOVE_SOURCE_"+str(e)) from None
def current_eligible(now,previous_identities,*,correction_review_passed,fresh_research_failure=None,fetch=fetch_html):
 if now.tzinfo is None:raise CandidateError("GLOVE_DATE_INVALID")
 if correction_review_passed is not True:raise CandidateError("GLOVE_REVIEW_REQUIRED")
 if fresh_research_failure not in FRESH_UNAVAILABLE:raise CandidateError("GLOVE_NEWS_RESEARCH_RECEIPT_REQUIRED")
 if type(previous_identities) not in (list,set,tuple) or any(not isinstance(x,str) for x in previous_identities):raise CandidateError("GLOVE_LEDGER_UNAVAILABLE")
 if {IDENTITY,SOURCE_ID}.intersection(previous_identities):raise CandidateError("GLOVE_IDENTITY_ALREADY_POSTED")
 m=manifest();proof={}
 known={norm(IDENTITY),norm(SOURCE_ID),norm(m["canonical_topic"]),*(norm(x) for x in m["topic_aliases"])}
 if known.intersection(norm(x) for x in previous_identities):raise CandidateError("GLOVE_IDENTITY_ALREADY_POSTED")
 for url,anchors in ANCHORS.items():
  raw=fetch(url)
  if not isinstance(raw,bytes) or not raw or len(raw)>MAX_HTML:raise CandidateError("GLOVE_SOURCE_INVALID")
  try:
   p=Visible();p.feed(raw.decode("utf-8"));p.close();content=norm(" ".join(p.parts))
  except Exception:raise CandidateError("GLOVE_SOURCE_PARSE_FAILED") from None
  if not all(norm(x) in content for x in anchors):raise CandidateError("GLOVE_SOURCE_CHANGED_REVIEW_REQUIRED")
  proof[url]={"page_sha256":sha256(raw).hexdigest(),"reviewed_anchor_sha256":canonical_sha(list(anchors))}
 return {"account":"nursing","category":"nursing_concept","identity":IDENTITY,"official_url":WHO,"observed_at":now.isoformat(),"published_at":None,"event_at":None,"facts":m["facts"],"normalized_content_sha256":m["normalized_content_sha256"],"source_reviewed":True,"fresh_news_status":"unavailable_not_no_news","fresh_research_failure":fresh_research_failure,"current_source_evidence":proof}
def frame_source(width=1080):
 from .renderer import Renderer
 m=manifest();r=Renderer(width,width*16//9)
 return m,r.image,r
