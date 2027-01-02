"""Source-specific IBPS reserve-list candidate, not recurring activation.

Runtime rechecks exact official list rows; no access to candidate login or
personal result. Date-only publication precision is preserved. Original
native 3D prop animation frames are generated, never a pre-rendered MP4.
"""
from __future__ import annotations
import datetime as dt
from hashlib import sha256
from html.parser import HTMLParser
import json,re,socket,ssl,time
from urllib.error import HTTPError,URLError
from pathlib import Path
from urllib import request
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parent
IST=ZoneInfo("Asia/Kolkata")
URL="https://www.ibps.in/index.php/rural-bank-xiv/"
IDENTITY="ibps-crp-rrbs-xiv-office-assistants-reserve-list-20261231"
SOURCE_ID="exams.ibps.rrbs-xiv.office-assistants.reserve-list.20261231.v1"
TRANSCRIPT_SHA="e422d5e1930f2519ad626be9f61c34965420588e5a7646f842d758ef02a54561"
FACTS_SHA="5894aec5e51842601a5b00d6a2c95d5494112d37047677b0e9c05d59d991bace"
SCENE_PLAN_SHA="13fb59a960e69d3f1b8bc067fb0fb8136e0ecb5f0232e4ce39bbf3dfa1f5022a"
CAPTION_SHA="d138fb350dbaeb2f913057661c4ef67e7fb1a5769671980a6b945ffdfa4733e2"
DATE=dt.date(2026,12,31)
ROWS=(
 ("31 Dec 2026","Provisional Allotment under Reserve List for CRP-RRBs–XIV-Office Assistants (Multipurpose)",
  "ibpsreg.ibps.in","/rrbxivaug25/xgparla_dec26/login.php"),
 ("31 Dec 2026","Notification Regarding CRP-RRBs–XIV (Provisional Allotment - Reserve List)- Office Assistants (Multipurpose)",
  "www.ibps.in","/index.php/notification-regarding-crp-rrbsxiv-provisional-allotment-reserve-list-office-assistants-multipurpose/"),
)
class CandidateError(RuntimeError):pass
def canonical_sha(x):
    return sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def manifest():
    x=json.loads((ROOT/"manifest.json").read_text(encoding="utf8"))
    if (x["account"]!="exams" or x["category"]!="banking" or x["identity"]!=IDENTITY or x["source_id"]!=SOURCE_ID
        or x["official_url"]!=URL or x["published_date_ist"]!=DATE.isoformat() or x["source_reviewed"] is not True
        or x["transcript_sha256"]!=TRANSCRIPT_SHA or sha256(x["transcript"].encode()).hexdigest()!=TRANSCRIPT_SHA
        or x["normalized_content_sha256"]!=FACTS_SHA or canonical_sha(x["facts"])!=FACTS_SHA
        or x["scene_plan_sha256"]!=SCENE_PLAN_SHA or canonical_sha(x["sections"])!=SCENE_PLAN_SHA
        or x["caption_sha256"]!=CAPTION_SHA or sha256(x["caption"].encode()).hexdigest()!=CAPTION_SHA
        or " ".join(s["script"] for s in x["sections"])!=x["transcript"] or len(x["sections"])!=5 or x["voice"]["name"]!="Kore"):
        raise CandidateError("IBPS_MANIFEST_PIN_MISMATCH")
    return x
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k):raise CandidateError("IBPS_SOURCE_REDIRECT_HELD")
def fetch_listing(url,*,opener=None,pause=time.sleep):
    if url!=URL:raise CandidateError("IBPS_SOURCE_URL_REJECTED")
    op=request.build_opener(NoRedirect()) if opener is None else opener
    for attempt in range(3):
        delay=2**attempt;reason="IBPS_SOURCE_NETWORK_UNAVAILABLE"
        transient=False
        try:
            with op.open(request.Request(url,headers={"User-Agent":"JustMockAI-source-review/1.0","Accept":"text/html"}),timeout=25) as r:
                if r.status!=200 or r.geturl()!=URL or r.headers.get("Content-Type","").split(";")[0].lower()!="text/html":
                    raise CandidateError("IBPS_SOURCE_RESPONSE_INVALID")
                data=r.read(3*1024*1024+1)
            return data
        except CandidateError:raise
        except HTTPError as exc:
            reason="IBPS_SOURCE_HTTP_"+str(exc.code);transient=exc.code in (429,500,502,503,504)
            retry_after=exc.headers.get("Retry-After") if exc.headers else None
            if retry_after is not None:
                # Numeric short source retry only. Unknown date/long delay holds.
                if not retry_after.isdecimal() or int(retry_after)>10:transient=False
                else:delay=max(delay,int(retry_after))
        except (TimeoutError,socket.timeout):
            reason="IBPS_SOURCE_TIMEOUT";transient=True
        except URLError as exc:
            cause=exc.reason
            if isinstance(cause,ssl.SSLCertVerificationError):
                reason="IBPS_SOURCE_TLS_UNVERIFIED"
            elif isinstance(cause,(TimeoutError,socket.timeout)):
                reason="IBPS_SOURCE_TIMEOUT";transient=True
            elif isinstance(cause,socket.gaierror) and cause.errno==socket.EAI_AGAIN:
                reason="IBPS_SOURCE_DNS_TEMPORARY";transient=True
            else:reason="IBPS_SOURCE_NETWORK_UNAVAILABLE"
        except (ssl.SSLError,ValueError):
            reason="IBPS_SOURCE_TLS_OR_PROTOCOL_INVALID"
        except Exception:
            reason="IBPS_SOURCE_UNAVAILABLE"
        if not transient or attempt==2:raise CandidateError(reason) from None
        pause(delay)
    raise CandidateError("IBPS_SOURCE_UNAVAILABLE")
class Listing(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.links=[];self.href=None;self.words=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":self.href=dict(attrs).get("href");self.words=[]
    def handle_data(self,data):
        if self.href:self.words.append(data)
    def handle_endtag(self,tag):
        if tag=="a" and self.href:
            self.links.append((" ".join(" ".join(self.words).split()),self.href));self.href=None;self.words=[]
def verify_listing(data):
    if not isinstance(data,bytes) or not 100<=len(data)<=3*1024*1024:raise CandidateError("IBPS_SOURCE_BYTES_INVALID")
    parser=Listing()
    try:parser.feed(data.decode("utf-8"))
    except (UnicodeError,ValueError):raise CandidateError("IBPS_SOURCE_PARSE_FAILED") from None
    found=[]
    for text,href in parser.links:
        if "office assistants" not in text.lower():continue
        match=re.match(r"^(\d{1,2} [A-Za-z]{3} \d{4}) ",text)
        if not match and re.search(r"reserve list|provisional allotment|corrigendum|correction",text,re.I):
            raise CandidateError("IBPS_UNDATED_RELEVANT_NOTICE_REVIEW")
        if match:
            try:day=dt.datetime.strptime(match[1],"%d %b %Y").date()
            except ValueError:raise CandidateError("IBPS_SOURCE_DATE_CHANGED") from None
            # New or amended Office Assistants notice requires independent
            # review; never assume same result facts after a correction.
            if day>DATE or (day==DATE and not any(text==dd+" "+tt for dd,tt,_,_ in ROWS)):
                raise CandidateError("IBPS_NEW_OFFICE_ASSISTANTS_NOTICE_REVIEW")
        for date,title,host,path in ROWS:
            if text==date+" "+title:
                u=urlparse(href)
                try:port=u.port
                except ValueError:raise CandidateError("IBPS_SOURCE_LINK_CHANGED") from None
                if u.hostname!=host or u.path!=path or u.scheme not in ("https","http") or u.username or u.password or port is not None or u.fragment:
                    raise CandidateError("IBPS_SOURCE_LINK_CHANGED")
                if host=="ibpsreg.ibps.in":
                    if sha256(u.query.encode()).hexdigest()!="55505adfcb8f5f7001fbaeac8760fc915986cf2b5b77ed19cf3b720e1cbe86db":raise CandidateError("IBPS_SOURCE_LINK_CHANGED")
                elif u.query:raise CandidateError("IBPS_SOURCE_LINK_CHANGED")
                found.append((date,title,host,path))
    if sorted(found)!=sorted(ROWS):raise CandidateError("IBPS_SOURCE_ROWS_MISSING_OR_CHANGED")
    # Do not return or navigate result login URL (raw listing uses HTTP).
    return {"raw_html_sha256":sha256(data).hexdigest(),"normalized_rows_sha256":canonical_sha(ROWS),"rows_verified":2}
def current_eligible(now,previous_identities,*,correction_review_passed,fetch=fetch_listing):
    if not isinstance(now,dt.datetime) or now.tzinfo is None:raise CandidateError("IBPS_DATE_INVALID")
    day=now.astimezone(IST).date()
    if not 0<=(day-DATE).days<=2:raise CandidateError("IBPS_DATE_ONLY_NEWS_NOT_FRESH")
    if type(previous_identities) not in (tuple,set,list) or any(not isinstance(x,str) for x in previous_identities):
        raise CandidateError("IBPS_LEDGER_UNAVAILABLE")
    if IDENTITY in previous_identities:raise CandidateError("IBPS_ALREADY_POSTED")
    if correction_review_passed is not True:raise CandidateError("IBPS_CORRECTION_REVIEW_REQUIRED")
    m=manifest();source=verify_listing(fetch(URL))
    return {"account":"exams","category":"banking","identity":IDENTITY,"official_url":URL,
            "observed_at":now.astimezone(dt.timezone.utc).isoformat(),"published_date_ist":DATE.isoformat(),
            "published_at_precision":"date-only","facts":m["facts"],"normalized_content_sha256":FACTS_SHA,
            "source_reviewed":True,**source}
def frame_source(width=1080):
    from .renderer import Renderer
    m=manifest();r=Renderer(width,width*16//9)
    return m,r.image,r
# Semantically meaningful original SFX, timed to actual reviewed scene starts.
# Existing approved mix adapter must duck/omit overlaps and verify actual audio.
FOLEY_CUE_PLAN=(
 {"scene":0,"effect":"pop","offset_seconds":.08,"purpose":"news reveal"},
 {"scene":1,"effect":"whoosh","offset_seconds":.08,"purpose":"banking context"},
 {"scene":2,"effect":"pop","offset_seconds":.08,"purpose":"official navigation"},
 {"scene":4,"effect":"clap","offset_seconds":.08,"purpose":"provisional distinction"},
)
