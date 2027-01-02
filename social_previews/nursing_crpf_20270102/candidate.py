"""Source-specific original CRPF nursing application-opening candidate.
No provider credentials, speech request, scheduled activation, or publishing.
At job runtime, an orchestrator must select eligible news, verify current
official bytes and corrections/ledger, then invoke native frames on measured
narration timing. No pre-rendered final video is permitted.
"""
from __future__ import annotations
import datetime as dt
from hashlib import sha256
import json
from pathlib import Path
from urllib import request
from urllib.parse import urljoin,urlparse
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parent
IST=ZoneInfo("Asia/Kolkata")
SOURCE_ID="crpf.paramedical.si-staff-nurse.20270101.application-open.v1"
IDENTITY="crpf-paramedical-2027-application-open-si-staff-nurse"
TRANSCRIPT_SHA="bfdd1e87399d50c473f075ee66cf79f5026ee83085f69413410624aab0941203"
FACTS_SHA="d86c4969579603ba900a67c5b0db24190bc2c8859aec4df4f31516d0e68e1cbe"
CAPTION_SHA="c63950407589a07ad92e513cd8225339a1a0a3b30744d925845d32069a9e1211"
SCENE_PLAN_SHA="6dc12732905452bf7e44933726f9ab41dc16a19ee124d6b491faf24cfb102540"
PDF={
 "application_notice":("https://rect.crpf.gov.in/Upload/Recruitment/Notice_PARAMEDICAL_STAFF_2027-599.pdf","718fabb73852db9ab971a8e7fda6a70d6aadf19a1da2067633f5c51d40e60dca"),
 "original_advertisement":("https://rect.crpf.gov.in/Upload/Recruitment/NOTICE_FOR_RECRUITMENT_OF_PARA_MEDICAL_STAFF_IN_CRPF_340122026-630.pdf","d62eb822fb12e8f62bcffccfc422578c00b47e0f65beb7db99546e0e9b59395f"),
 "amendment_notice":("https://rect.crpf.gov.in/Upload/Recruitment/Amendment_notice_for_PARAMEDICAL_STAFF_2027-494.pdf","329252479bb1ba4a13472832ddfab5cc71c0c5b66f35ab79a7f4ff284e258220")}
MAX_PDF=12*1024*1024
LISTING_URL="https://rect.crpf.gov.in/"
MAX_LISTING=2*1024*1024
class CandidateError(RuntimeError):pass

def canonical_sha(x):
 return sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def manifest():
 m=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
 if (m["account"]!="nursing" or m["category"]!="recruitment" or m["source_id"]!=SOURCE_ID or m["identity"]!=IDENTITY
     or m["official_url"]!=PDF["application_notice"][0] or m["original_advertisement_url"]!=PDF["original_advertisement"][0]
     or m["amendment_url"]!=PDF["amendment_notice"][0]
     or m["official_application"]!="https://recruitment.crpf.gov.in/"
     or m["source_pdf_sha256"]!={k:v[1] for k,v in PDF.items()}
     or m["source_reviewed"] is not True or m["published_at"]!="2026-12-31"
     or m["event_at"]!="2027-01-01T00:00:00+05:30"
     or m["transcript_sha256"]!=TRANSCRIPT_SHA or sha256(m["transcript"].encode()).hexdigest()!=TRANSCRIPT_SHA
     or m["normalized_content_sha256"]!=FACTS_SHA or canonical_sha(m["facts"])!=FACTS_SHA
     or m["scene_plan_sha256"]!=SCENE_PLAN_SHA or canonical_sha(m["sections"])!=SCENE_PLAN_SHA
     or len(m["sections"])!=5 or " ".join(s["script"] for s in m["sections"])!=m["transcript"]
     or [len(s["script"].split()) for s in m["sections"]]!=[26,31,24,26,17]
     or m["caption_sha256"]!=CAPTION_SHA or sha256(m["caption"].encode()).hexdigest()!=CAPTION_SHA
     or m["voice"]["name"]!="Kore"):
  raise CandidateError("CRPF_MANIFEST_PIN_MISMATCH")
 return m

class NoRedirect(request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):raise CandidateError("CRPF_SOURCE_REDIRECT_HELD")

def fetch_pdf(url):
 if url not in [v[0] for v in PDF.values()]:raise CandidateError("CRPF_SOURCE_URL_REJECTED")
 try:
  with request.build_opener(NoRedirect()).open(request.Request(url,headers={"User-Agent":"JustMockAI-source-review/1.0","Accept":"application/pdf"}),timeout=30) as r:
   if r.status!=200 or r.geturl()!=url or r.headers.get("Content-Type","").split(";")[0].strip().lower()!="application/pdf":
    raise CandidateError("CRPF_SOURCE_NOT_PDF")
   raw=r.read(MAX_PDF+1)
 except CandidateError:raise
 except Exception:raise CandidateError("CRPF_SOURCE_UNAVAILABLE") from None
 if not raw.startswith(b"%PDF-") or len(raw)>MAX_PDF:raise CandidateError("CRPF_SOURCE_INVALID")
 return raw

def verify_current_sources(fetch=fetch_pdf):
 m=manifest();verified={}
 for name,(url,expected) in PDF.items():
  raw=fetch(url)
  if not isinstance(raw,bytes) or not raw.startswith(b"%PDF-") or len(raw)>MAX_PDF or sha256(raw).hexdigest()!=expected:
   raise CandidateError("CRPF_SOURCE_CHANGED_REVIEW_REQUIRED")
  verified[name]=expected
 return verified


class ParamGroup(HTMLParser):
 """Exact current recruitment section, stop at next h3; any new PDF blocks."""
 def __init__(self):
  super().__init__(convert_charrefs=True);self.heading=None;self.in_group=False;self.groups=0;self.links=set();self.closed=False
 def handle_starttag(self,tag,attrs):
  if tag=="h3":
   if self.in_group:self.closed=True
   self.in_group=False;self.heading=[]
  if tag=="a" and self.in_group:
   href=dict(attrs).get("href","")
   if href:
    url=urljoin(LISTING_URL,href);parsed=urlparse(url)
    if parsed.path.lower().endswith(".pdf"):
     if parsed.scheme!="https" or parsed.hostname!="rect.crpf.gov.in" or parsed.username or parsed.password or parsed.query or parsed.fragment:
      raise CandidateError("CRPF_LISTING_UNVERIFIED_PDF")
     self.links.add(url)
 def handle_data(self,data):
  if self.heading is not None:self.heading.append(data)
 def handle_endtag(self,tag):
  if tag=="h3" and self.heading is not None:
   name=" ".join("".join(self.heading).split()).lower()
   self.heading=None
   if name=="1 ) recruitment of paramedical staff-2027":
    self.groups+=1;self.in_group=True

def fetch_listing():
 try:
  with request.build_opener(NoRedirect()).open(request.Request(LISTING_URL,headers={"User-Agent":"JustMockAI-source-review/1.0","Accept":"text/html"}),timeout=25) as r:
   if r.status!=200 or r.geturl()!=LISTING_URL or r.headers.get("Content-Type","").split(";")[0].strip().lower()!="text/html":
    raise CandidateError("CRPF_LISTING_INVALID")
   raw=r.read(MAX_LISTING+1)
 except CandidateError:raise
 except Exception:raise CandidateError("CRPF_LISTING_UNAVAILABLE") from None
 if len(raw)>MAX_LISTING:raise CandidateError("CRPF_LISTING_TOO_LARGE")
 return raw

def verify_current_listing(fetch=fetch_listing):
 raw=fetch()
 if not isinstance(raw,bytes) or not raw or len(raw)>MAX_LISTING:raise CandidateError("CRPF_LISTING_INVALID")
 parser=ParamGroup()
 try:parser.feed(raw.decode("utf-8",errors="strict"));parser.close()
 except CandidateError:raise
 except Exception:raise CandidateError("CRPF_LISTING_PARSE_FAILED") from None
 expected={v[0] for v in PDF.values()}
 if parser.groups!=1 or not parser.closed or parser.links!=expected:
  raise CandidateError("CRPF_LISTING_CHANGED_REVIEW_REQUIRED")
 return {"official_listing_url":LISTING_URL,"listing_sha256":sha256(raw).hexdigest(),"reviewed_pdf_links":sorted(expected)}

def current_eligible(now,previous_identities,*,correction_review_passed,fetch=fetch_pdf,listing_fetch=fetch_listing):
 """Source candidate, not broad discovery. Caller must independently review
    official listing for changes/corrigenda and provide real durable published IDs.
    No inferred publication timestamp: signed notice date is date-only; the
    exact opening EVENT is the freshness reference. Reject if 48h passed.
 """
 if now.tzinfo is None:raise CandidateError("CRPF_DATE_INVALID")
 m=manifest();event=dt.datetime.fromisoformat(m["event_at"])
 if not dt.timedelta(0)<=now-event<=dt.timedelta(hours=48):raise CandidateError("CRPF_EVENT_NOT_FRESH")
 if type(previous_identities) not in (list,set,tuple) or any(not isinstance(x,str) for x in previous_identities):
  raise CandidateError("CRPF_LEDGER_UNAVAILABLE")
 if IDENTITY in previous_identities:raise CandidateError("CRPF_IDENTITY_ALREADY_POSTED")
 if correction_review_passed is not True:raise CandidateError("CRPF_CORRECTION_REVIEW_REQUIRED")
 listing=verify_current_listing(listing_fetch)
 verified=verify_current_sources(fetch)
 return {"account":"nursing","category":"recruitment","identity":IDENTITY,"official_url":m["official_url"],
         "observed_at":now.astimezone(IST).isoformat(),"published_at":m["published_at"],"published_at_precision":"date-only",
         "event_at":m["event_at"],"facts":m["facts"],"normalized_content_sha256":FACTS_SHA,
         "source_reviewed":True,"verified_pdf_sha256":verified,"official_listing":listing}

def frame_source(width=1080):
 """Native real 3D generation at call time. Each frame is freshly rendered."""
 from .renderer import Renderer
 m=manifest()
 r=Renderer(width,width*16//9)
 def frame(scene,progress):return r.image(scene,progress)
 return m,frame,r

# Original non-musical SFX cue plan: transition offsets relative to *actual*
# measured scene starts. Caller must use speech-aware ducking and skip unsafe
# overlap, never fabricate ASR timings. No source audio or copyrighted music.
FOLEY_CUE_PLAN=(
 {"scene":0,"effect":"paper-slide","offset_seconds":.08,"purpose":"document entrance"},
 {"scene":1,"effect":"paper-tap","offset_seconds":.08,"purpose":"qualification sheet reveal"},
 {"scene":2,"effect":"soft-click","offset_seconds":.08,"purpose":"calendar/physical-test cue"},
 {"scene":3,"effect":"calendar-tap","offset_seconds":.08,"purpose":"deadline reveal"},
)
