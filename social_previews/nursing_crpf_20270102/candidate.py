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
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parent
IST=ZoneInfo("Asia/Kolkata")
SOURCE_ID="crpf.paramedical.si-staff-nurse.20270101.application-open.v1"
IDENTITY="crpf-paramedical-2027-application-open-si-staff-nurse"
TRANSCRIPT_SHA="2d554a37b7f2bfa02e0793f45834b5ac1e83e11d66effba2ca093a1f77ab38cf"
FACTS_SHA="862b2e81cac2425e3c9293b9ef60cae116e939550fdfd50f8bdc07113bdcc337"
CAPTION_SHA="4c46b3633f3b6ba6f902c5da517e5c0aa7bef4e042fba7e5a74a579edf91ffbd"
SCENE_PLAN_SHA="6a2bb9901316ad98dd76293fb8a3f381a21b4660b38f7483cd95ff3dd00784c0"
PDF={
 "application_notice":("https://rect.crpf.gov.in/Upload/Recruitment/Notice_PARAMEDICAL_STAFF_2027-599.pdf","718fabb73852db9ab971a8e7fda6a70d6aadf19a1da2067633f5c51d40e60dca"),
 "original_advertisement":("https://rect.crpf.gov.in/Upload/Recruitment/NOTICE_FOR_RECRUITMENT_OF_PARA_MEDICAL_STAFF_IN_CRPF_340122026-630.pdf","d62eb822fb12e8f62bcffccfc422578c00b47e0f65beb7db99546e0e9b59395f")}
MAX_PDF=12*1024*1024
class CandidateError(RuntimeError):pass

def canonical_sha(x):
 return sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def manifest():
 m=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
 if (m["account"]!="nursing" or m["category"]!="recruitment" or m["source_id"]!=SOURCE_ID or m["identity"]!=IDENTITY
     or m["official_url"]!=PDF["application_notice"][0] or m["original_advertisement_url"]!=PDF["original_advertisement"][0]
     or m["official_application"]!="https://recruitment.crpf.gov.in/"
     or m["source_pdf_sha256"]!={k:v[1] for k,v in PDF.items()}
     or m["source_reviewed"] is not True or m["published_at"]!="2026-12-31"
     or m["event_at"]!="2027-01-01T00:00:00+05:30"
     or m["transcript_sha256"]!=TRANSCRIPT_SHA or sha256(m["transcript"].encode()).hexdigest()!=TRANSCRIPT_SHA
     or m["normalized_content_sha256"]!=FACTS_SHA or canonical_sha(m["facts"])!=FACTS_SHA
     or m["scene_plan_sha256"]!=SCENE_PLAN_SHA or canonical_sha(m["sections"])!=SCENE_PLAN_SHA
     or len(m["sections"])!=5 or " ".join(s["script"] for s in m["sections"])!=m["transcript"]
     or [len(s["script"].split()) for s in m["sections"]]!=[27,31,25,26,11]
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

def current_eligible(now,previous_identities,*,correction_review_passed,fetch=fetch_pdf):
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
 verified=verify_current_sources(fetch)
 return {"account":"nursing","category":"recruitment","identity":IDENTITY,"official_url":m["official_url"],
         "observed_at":now.astimezone(IST).isoformat(),"published_at":m["published_at"],"published_at_precision":"date-only",
         "event_at":m["event_at"],"facts":m["facts"],"normalized_content_sha256":FACTS_SHA,
         "source_reviewed":True,"verified_pdf_sha256":verified}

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
