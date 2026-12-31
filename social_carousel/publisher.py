"""Safe scheduled publishing of six-card JustMockAI Nursing quizzes.

Credentials never enter git, captions, logs, or command-line arguments.
Live operation is deliberately opt-in and restricted to the verified account.
"""
import argparse, datetime as dt, json, os, re, subprocess, tempfile, time
from http.client import HTTPException
from difflib import SequenceMatcher
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib import request, parse, error
from question_bank import load_bank, fingerprint, normalized_stem
import approved_template as theme
import nursing_brand as nursing
from recovery_event import event_mode
from schedule_profile import SCHEDULE_CUTOVER,carousel_hours,delivery_minutes,nominal_aliases
from manual_publish_event import manual_event,verify_live_manual,DSSSB_NOTICE_COMMAND,DSSSB_NOTICE_DAY
from concept_lessons import choose_lesson, render_lesson, lesson_caption
from image_questions import BANK as IMAGE_BANK, load_images, choose_image, render_image_question
from verified_pyq import ROWS as VERIFIED_ROWS, load_verified, verified_evidence, eligible_verified, full_posts

ROOT=Path(__file__).resolve().parents[1]
TZ=ZoneInfo("Asia/Kolkata")
LEGACY_CRONS={"30 0 * * *":6,"30 7 * * *":13,"30 12 * * *":18}
CRONS={"30 1 * * *":7,"30 7 * * *":13}
SLOTS=list(CRONS.values())
# Historical formats retained for offline editorial validation only.
LEGACY_SLOTS=(6,11,14,18,22)
BRANCH="sarkaripe-social-publisher-state"
ACCOUNT="sarkaripe.nursing"
DEFAULT_API_VERSION="v25.0"
# Previously reviewed and published externally. Never automatically re-use these stems.
LEGACY=[
 "Which type of lung cell makes surfactant, the substance that helps keep a newborn’s air sacs open?",
 "A child’s chest X-ray shows a classic boot-like heart shape. Which condition is it associated with?"
]

def run_git(root,*args, capture=True):
    p=subprocess.run(["git","-C",str(root),*args],text=True,stdout=subprocess.PIPE if capture else None,stderr=subprocess.PIPE)
    if p.returncode: raise RuntimeError(f"Git operation failed ({args[0]}) [exit {p.returncode}].")
    return p.stdout.strip() if capture else ""

def slot_for(now,cron):
    crons=LEGACY_CRONS if now.date()<SCHEDULE_CUTOVER else CRONS
    if cron not in crons: raise ValueError("Unexpected schedule; no publishing.")
    h=crons[cron]
    target=now.replace(hour=h,minute=0,second=0,microsecond=0)
    if not 0<=(now-target).total_seconds()<=delivery_minutes(now.date(),h)*60: raise ValueError("Outside the scheduled delivery window.")
    return f"{target.date().isoformat()}-{h:02d}", h

def existing_slot(data, slot):
    """Preserve the verified 10 AM publication for the schedule transition day."""
    slots=data["slots"]
    aliases=[key for key in nominal_aliases(slot) if key in slots]
    if len(aliases)>1: raise RuntimeError("Multiple same-day nominal media keys; reconcile before publishing.")
    if aliases: return aliases[0]
    if slot=="2026-12-28-11" and "2026-12-28-10" in slots:
        return "2026-12-28-10"
    return None

def test_slot_for(now):
    # The first test replaces today's nearest scheduled slot, avoiding a
    # second post for the same slot when the scheduler starts.
    h=min(carousel_hours(now.date()),key=lambda h:abs((now-now.replace(hour=h,minute=0,second=0,microsecond=0)).total_seconds()))
    return f"{now.date().isoformat()}-{h:02d}",h

def test_confirmed(data):
    entry=data["slots"].get(data.get("test_slot"),{})
    return entry.get("status")=="published" and entry.get("test_verified") is True and bool(entry.get("permalink"))

def fresh_state():
    return {"version":1,"slots":{},"used_stems":[fingerprint(q) for q in LEGACY],"used_ids":[],
            "used_stem_texts":[normalized_stem(q) for q in LEGACY]}

def historical_stems(ledger,bank):
    used=set(ledger["used_stems"]); ids=set(ledger["used_ids"])
    history=set(ledger.get("used_stem_texts",[]))
    history.update(normalized_stem(q) for q in LEGACY)
    history.update(normalized_stem(q.stem) for q in bank if q.id in ids or q.stem_hash in used)
    return history

def remember_questions(ledger,questions,bank=()):
    # Backwards compatible: old ledgers retain every existing exact fingerprint
    # and question ID; new selections additionally retain normalized stem text.
    history=historical_stems(ledger,bank)
    ledger["used_stems"].extend(q.stem_hash for q in questions)
    ledger["used_ids"].extend(q.id for q in questions)
    history.update(normalized_stem(q.stem) for q in questions)
    ledger["used_stem_texts"]=sorted(history)

def near_duplicate(a,b):
    """Conservative lexical near-duplicate screening, not semantic AI."""
    if a==b: return True
    aa,bb=set(a.split()),set(b.split())
    if min(len(aa),len(bb))<5: return False
    overlap=len(aa&bb)/len(aa|bb)
    if overlap>=.83: return True
    return overlap>=.65 and SequenceMatcher(None,a,b,autojunk=False).ratio()>=.90

def difficulty_plan(day,h):
    # Concept lessons are not MCQs. Practice is easy-first with Q3 Easy.
    if h not in LEGACY_SLOTS: raise ValueError("Unknown historical practice slot.")
    return () if h==14 else ("Easy","Medium","Easy")

class State:
    def __init__(self, repo):
        self.repo=repo; self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/"state"
        remote=run_git(repo,"ls-remote","--heads","origin",f"refs/heads/{BRANCH}")
        if remote:
            run_git(repo,"fetch","--no-tags","--depth=1","origin",f"refs/heads/{BRANCH}")
            run_git(repo,"worktree","add","--detach",str(self.path),"FETCH_HEAD")
        else:
            run_git(repo,"worktree","add","--detach","--no-checkout",str(self.path),"HEAD")
            run_git(self.path,"switch","--orphan",BRANCH)
        p=self.path/"ledger.json"
        self.data=json.loads(p.read_text()) if p.exists() else fresh_state()
        if self.data.get("version")!=1: raise RuntimeError("Unknown ledger version.")
    def save(self, msg):
        (self.path/"ledger.json").write_text(json.dumps(self.data,indent=2,sort_keys=True)+"\n")
        run_git(self.path,"add","--","ledger.json")
        run_git(self.path,"-c","user.name=SarkariPe Publisher","-c","user.email=actions@users.noreply.github.com","commit","-m","[CF-Pages-Skip] "+msg)
        # Never force-push; a competing writer causes a safe failure before publishing.
        run_git(self.path,"push","origin",f"HEAD:refs/heads/{BRANCH}")
        return run_git(self.path,"rev-parse","HEAD")
    def close(self):
        try: run_git(self.repo,"worktree","remove","--force",str(self.path))
        finally: self.tmp.cleanup()

class TemporaryMedia:
    """Publish only the current six JPEGs on a dedicated short-lived ref.

    No media bytes in the permanent ledger history. Keep the ref when Meta's
    result is uncertain, and delete only our exact ref after confirmed success.
    """
    def __init__(self,repo,slot,images):
        self.repo=repo
        self.ref=f"refs/heads/sarkaripe-social-media/{slot}"
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"media"
        existing=run_git(repo,"ls-remote","--heads","origin",self.ref)
        if existing: raise RuntimeError("Temporary media ref already exists; do not overwrite it.")
        run_git(repo,"worktree","add","--detach","--no-checkout",str(self.path),"HEAD")
        self.commit=None
        try:
            run_git(self.path,"switch","--orphan",self.ref.removeprefix("refs/heads/"))
            self.paths=write_media(images,self.path)
            run_git(self.path,"add","--",*[p.name for p in self.paths])
            run_git(self.path,"-c","user.name=SarkariPe Publisher","-c","user.email=actions@users.noreply.github.com","commit","-m","[CF-Pages-Skip] Temporary carousel "+slot)
            self.commit=run_git(self.path,"rev-parse","HEAD")
            run_git(self.path,"push","origin",f"HEAD:{self.ref}")
        finally:
            run_git(repo,"worktree","remove","--force",str(self.path))
            self.tmp.cleanup()
    def remove_confirmed(self):
        # Never delete a ref that someone else has changed.
        current=run_git(self.repo,"ls-remote","--heads","origin",self.ref).split()
        if current and current[0]==self.commit:
            run_git(self.repo,"push",f"--force-with-lease={self.ref}:{self.commit}","origin",":"+self.ref)
        elif current:
            print("Temporary ref changed independently; retained for manual cleanup.")

def validate_public_images(urls):
    for url in urls:
        for attempt in range(6):
            try:
                with request.urlopen(request.Request(url,method="HEAD"),timeout=12) as resp:
                    if resp.status==200 and resp.headers.get("Content-Type","").startswith("image/"):
                        break
            except (error.HTTPError,error.URLError,TimeoutError):
                pass
            time.sleep(5)
        else:
            raise RuntimeError("Public preview image unavailable; no media publication attempted.")

class NoRedirect(request.HTTPRedirectHandler):
    # Never forward a bearer token to a redirected host.
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return None

class Meta:
    def __init__(self, token, version=DEFAULT_API_VERSION, user_id=""):
        if not isinstance(token,str) or not re.fullmatch(r"[!-~]+",token) or not re.fullmatch(r"v\d+\.\d+",version): raise RuntimeError("Meta token or API version missing/invalid.")
        if user_id and not user_id.isdigit(): raise RuntimeError("IG_USER_ID must be numeric.")
        self.token=token; self.base=f"https://graph.facebook.com/{version}/"; self.user_id=user_id
        self.opener=request.build_opener(NoRedirect())
    def call(self, endpoint, fields=None, post=False):
        params=parse.urlencode(fields or {})
        url=self.base+endpoint+("?" + params if params and not post else "")
        headers={"Authorization":"Bearer "+self.token,"Accept":"application/json"}
        try:
            req=request.Request(url,data=params.encode() if post else None,headers=headers,method="POST" if post else "GET")
            with self.opener.open(req,timeout=30) as resp: result=json.load(resp)
        except error.HTTPError as exc:
            # Do not print API response bodies (they may contain user data).
            code=""
            try:
                meta_error=json.loads(exc.read(65536)).get("error",{})
                code="; Meta code "+str(int(meta_error["code"]))
                if "error_subcode" in meta_error: code+="/"+str(int(meta_error["error_subcode"]))
            except (ValueError,TypeError,KeyError,AttributeError,OSError,HTTPException): pass
            raise RuntimeError(f"Instagram API HTTP {exc.code}{code}; check authorization and platform limits.") from None
        except (OSError,HTTPException,ValueError,TypeError):
            # Invalid headers, transport failures and malformed responses can
            # carry raw credential values or provider response bytes. Never
            # chain their messages into a public Actions log.
            raise RuntimeError("Instagram API request outcome uncertain; inspect ledger before retrying.") from None
        if not isinstance(result,dict) or "error" in result: raise RuntimeError("Instagram API refused the request.")
        return result
    def verify(self):
        # The Nursing account is explicitly configured. Never depend on the
        # system-user account-discovery edge, whose permission can be revoked.
        user=required_nursing_user_id(self.user_id)
        result=self.call(user,{"fields":"id,username"})
        name=nursing.confirmed_username(result.get("id",""),result.get("username"))
        # Rechecks in the same publisher process must see the same username.
        if getattr(self,"_verified_username",name)!=name:
            raise RuntimeError("Instagram Nursing account username changed mid-run; no further publication.")
        self._verified_username=name
        nursing.bind_verified_username(user,name)
        return user
    def verify_quota(self,user):
        rows=self.call(user+"/content_publishing_limit",{"fields":"quota_usage,config"}).get("data",[])
        if len(rows)!=1: raise RuntimeError("Instagram publishing quota unavailable.")
        row=rows[0]; used=row.get("quota_usage"); limit=row.get("config",{}).get("quota_total")
        if type(used) is not int or type(limit) is not int or used<0 or used>=limit:
            raise RuntimeError("Instagram publishing quota exhausted or unverified.")
        print(f"Verified publishing quota: {used}/{limit}.")
    def verified_permalink(self,media_id):
        result=self.call(media_id,{"fields":"id,media_type,permalink"})
        link=result.get("permalink","")
        try: url=parse.urlsplit(link)
        except (ValueError,TypeError,AttributeError):
            raise RuntimeError("Published carousel permalink could not be verified.") from None
        if (str(result.get("id",""))!=media_id or result.get("media_type")!="CAROUSEL_ALBUM"
            or url.scheme!="https" or url.netloc not in ("www.instagram.com","instagram.com")
            or not re.fullmatch(r"/p/[A-Za-z0-9_-]+/?",url.path)):
            raise RuntimeError("Published carousel permalink could not be verified.")
        # Only the validated public path is stored/printed. Strip tracking or
        # other unexpected query/fragment values; never log them verbatim.
        return parse.urlunsplit((url.scheme,url.netloc,url.path,"",""))
    def wait_ready(self, container):
        if not str(container).isdigit(): raise RuntimeError("Invalid Meta container ID.")
        for _ in range(24):
            status=self.call(str(container),{"fields":"status_code"}).get("status_code")
            if status=="FINISHED": return
            if status in ("ERROR","EXPIRED","PUBLISHED"): raise RuntimeError(f"Unexpected container status: {status}.")
            time.sleep(5)
        raise RuntimeError("Container processing exceeded two minutes.")
    def build(self,user,urls,caption):
        if len(urls)!=theme.SLIDE_COUNT: raise RuntimeError("Expected exactly six carousel children.")
        children=[]
        for url in urls:
            result=self.call(user+"/media",{"image_url":url,"is_carousel_item":"true"},True)
            child=str(result.get("id",""))
            self.wait_ready(child); children.append(child)
        result=self.call(user+"/media",{"media_type":"CAROUSEL","children":",".join(children),"caption":caption},True)
        carousel=str(result.get("id",""))
        self.wait_ready(carousel); return carousel
    def publish(self,user,container):
        result=self.call(user+"/media_publish",{"creation_id":container},True)
        media=str(result.get("id",""))
        if not media.isdigit(): raise RuntimeError("Publish response lacks media ID; reconcile before retry.")
        return media

def required_nursing_user_id(value):
    if not isinstance(value,str) or value!=nursing.ACCOUNT_ID:
        raise RuntimeError("IG_USER_ID must match the immutable authorized Nursing Graph account ID. Account discovery is disabled.")
    return value

def connected_meta():
    user=required_nursing_user_id(os.environ.get("IG_USER_ID",""))
    return Meta(os.environ.get("IG_ACCESS_TOKEN",""),os.environ.get("IG_API_VERSION") or DEFAULT_API_VERSION,user)

def verify_nursing_account(meta,expected=None):
    user=meta.verify()
    if expected is not None and user!=expected:
        raise RuntimeError("Instagram Nursing account changed; no publication.")
    meta.verify_quota(user)
    return user

def stats_for(date):
    data=json.loads((Path(__file__).parent/"brand_stats.json").read_text())
    age=(date-dt.date.fromisoformat(data["verified_on"])).days
    return data if 0<=age<=7 else None

def simple_words(text):
    """Small meaning-preserving plain-English edits only.

    Do not truncate, translate, paraphrase clinical terms, expand acronyms,
    change numbers/units, or remove qualifications. More substantial edits
    require human/agent clinical-source review of the existing question bank.
    """
    synonyms={"utilize":"use","utilizes":"uses","utilized":"used","utilization":"use",
              "prior to":"before","subsequent to":"after","in order to":"to",
              "approximately":"about","commence":"start","commences":"starts",
              "commenced":"started","obtain":"get","obtains":"gets","obtained":"got",
              "ensure":"make sure","ensures":"makes sure"}
    pattern=r"\b(?:"+"|".join(map(re.escape,sorted(synonyms,key=len,reverse=True)))+r")\b"
    def substitute(m):
        val=synonyms[m.group().lower()]
        return val.capitalize() if m.group()[0].isupper() else val
    return re.sub(pattern,substitute,text,flags=re.I)

def render(q,order):
    return [theme.question(order*2-1,order,q.label,q.stem,q.options,q.subject,difficulty=q.difficulty),
            theme.answer(order*2,order,q.label,q.letter,q.options["ABCD".index(q.letter)],
                         simple_words(q.explanation),simple_words(q.tip),q.subject,difficulty=q.difficulty)]

def choose(bank,ledger,h,day,initial=None,verified=False,reserved=()):
    if not difficulty_plan(day,h): raise ValueError("Concept slot must use prepare_slot, not the question picker.")
    used=set(ledger["used_stems"]); ids=set(ledger["used_ids"])
    # Recover old ledgers' stem text from current source material when possible.
    history=historical_stems(ledger,bank)
    history.update(reserved)
    candidates=[q for q in bank if q.difficulty in ("Easy","Medium","Difficult") and q.stem_hash not in used and q.id not in ids
                and (verified or q.subject.lower()!="cardiovascular system")]
    # Rotate chapters. Avoid a duplicate within one post and check all text fits the approved design.
    subjects=sorted({q.subject for q in candidates})
    if not subjects: raise RuntimeError("No unused eligible classified questions.")
    offset=(day.toordinal()+LEGACY_SLOTS.index(h))%len(subjects)
    order=subjects[offset:]+subjects[:offset]
    # Prefer actual NORCET-attributed adaptations, then other exam
    # adaptations, then honestly labelled original NORCET-style practice.
    def exam_rank(q):
        if verified: return 0 if q.exam.startswith("BHU ") else 1
        if q.label=="NORCET-style practice": return 2
        return 0 if re.search(r"\bNORCET\b",q.exam,re.I) else 1
    candidates.sort(key=lambda q:(exam_rank(q),order.index(q.subject),len(q.explanation.split()),q.id))
    chosen=[]; slides=[]; plan=list(difficulty_plan(day,h))
    if initial:
        item,first_slides=initial
        chosen.append(item); slides.extend(first_slides)
        history.add(normalized_stem(item.stem)); plan.remove(item.difficulty)
        # Keep the bonus Easy, including when the image itself is Medium.
        if plan[-1]!="Easy": plan.reverse()
    for difficulty in plan:
        for q in candidates:
            if q.difficulty!=difficulty: continue
            stem=normalized_stem(q.stem)
            if any(near_duplicate(stem,previous) for previous in history): continue
            # Avoid same teaching takeaway in one carousel.
            if any(q.id==old.id or q.stem_hash==old.stem_hash or fingerprint(q.tip)==fingerprint(old.tip) for old in chosen): continue
            if initial and normalized_stem(chosen[0].options['ABCD'.index(chosen[0].letter)]) in normalized_stem(q.stem+' '+q.options['ABCD'.index(q.letter)]): continue
            # Fifth-slide question never receives its correct letter, answer
            # title, explanation, or tip. It is always Easy.
            try:
                pair=render(q,len(chosen)+1) if len(chosen)<2 else [
                    theme.question(5,3,q.label,q.stem,q.options,q.subject,challenge=True,difficulty=q.difficulty)]
            except (AssertionError,ValueError): continue
            chosen.append(q); slides.extend(pair); history.add(stem)
            break
        else:
            raise RuntimeError(f"Insufficient unused, eligible {difficulty} questions that fit the design. No publication.")
    slides.append(theme.promo(theme.SLIDE_COUNT,stats_for(day)))
    if len(slides)!=theme.SLIDE_COUNT: raise RuntimeError("Incorrect carousel slide count.")
    return chosen,slides

def caption(questions,slot):
    from nursing_copy import answered_question,does_not_disclose,MAX_CAPTION
    subjects=" / ".join(dict.fromkeys(q.subject for q in questions))
    provenance="\n".join(f"Q{i} ({q.difficulty}): {q.exam}" + (" (independent source-based adaptation)" if q.label.endswith('Source-based') else " (recall-based adaptation)" if q.label.endswith('Recall-based') else " (original exam-pattern practice; not a PYQ)") for i,q in enumerate(questions,1))
    lead=(f"🩺 NORCET & Staff Nurse MCQ Practice | {subjects}\n\n"
          "Two MCQs with answers, plus an easy bonus challenge! Swipe to revise, then solve Q3.\n\n")
    tail=(provenance+"\nThese are source-linked or original exam-pattern practice questions, not verbatim official exam papers.\n\n"
          +f"💬 What's your answer to Q3? Comment A, B, C or D and tell us why. No answer revealed here. Save this for your next revision; follow {nursing.handle()} for free daily nursing practice.\n"
          +f"Practise more for FREE: {nursing.URL} (link in bio)\n"
          +"Telegram: https://t.me/sarkaripenursing\n\n"
          +"#NORCET #AIIMSNORCET #StaffNurse #NursingOfficer "+nursing.HASHTAG)
    # Include full reviewed Q1/Q2 explanations. Optional details may be omitted
    # only in whole blocks to preserve clinical meaning, caption bounds and Q3.
    for contrast,tip,links in ((True,True,True),(False,True,True),(False,True,False),(False,False,False)):
        blocks=[answered_question(q,i,include_sources=links,contrast=contrast,tip=tip) for i,q in enumerate(questions[:2],1)]
        if len(questions)>2:
            blocks=[block for block in blocks if does_not_disclose(block,questions[2])]
        result=lead+("\n\n".join(blocks)+"\n\n" if blocks else "")+tail
        if len(result)<=MAX_CAPTION:return result
    raise RuntimeError("Full reviewed MCQ caption exceeds Instagram limit.")

def prepare_legacy_slot(bank,ledger,h,day,root=ROOT):
    """Offline validation of retained historical quiz/PYQ/image templates; never scheduled."""
    if h==14:
        lesson=choose_lesson(ledger)
        slides=render_lesson(lesson)
        slides.append(theme.promo(theme.SLIDE_COUNT,stats_for(day)))
        if len(slides)!=theme.SLIDE_COUNT: raise RuntimeError("Incorrect concept slide count.")
        metadata={"content_mode":"concept","concept_id":lesson["id"],"topic":lesson["topic"],
                  "questions":[],"stems":[],
                  "evidence":[{"source":lesson["source_name"],"links":[lesson["source"]]}]}
        return [],slides,lesson_caption(lesson),metadata,lesson
    reserved=[normalized_stem(row["stem"]) for row in VERIFIED_ROWS]
    practice=[q for q in bank if q.path!=IMAGE_BANK.as_posix()]
    if h==11:
        items=load_images(root)
        item=choose_image(items,ledger,historical_stems(ledger,bank),near_duplicate)
        q=item.question
        first=[render_image_question(item),theme.answer(2,1,q.label,q.letter,q.options["ABCD".index(q.letter)],
                simple_words(q.explanation),simple_words(q.tip),q.subject,difficulty=q.difficulty)]
        chosen,slides=choose(practice,ledger,h,day,initial=(q,first),reserved=reserved)
        metadata={"content_mode":"image","image_id":q.id,"image_asset":item.asset.as_posix(),
                  "image_asset_blob":item.asset_blob}
        cap=caption(chosen,"").replace("NORCET & Staff Nurse MCQ Practice","Original image-based nursing practice",1)
    elif h==22:
        pool=load_verified(root)
        eligible=eligible_verified(pool,ledger,historical_stems(ledger,bank),near_duplicate)
        if full_posts(eligible)<1:
            print("PYQ_RESERVE_LOW: No complete unused verified PYQ set; no publication.",flush=True)
            raise RuntimeError("Insufficient unused verified official-paper/key PYQs.")
        chosen,slides=choose(eligible,ledger,h,day,verified=True)
        remaining=full_posts([q for q in eligible if q.id not in {x.id for x in chosen}])
        if remaining<3: print(f"PYQ_RESERVE_LOW: {remaining} unused complete verified PYQ posts remain.",flush=True)
        metadata={"content_mode":"verified_pyq","pyq_reserve_posts":remaining}
        evidence=[verified_evidence(q) for q in chosen]
        sources="\n".join(f"Q{i}: {e['exam']}, {e['source_item']}." for i,e in enumerate(evidence,1))
        links="\n".join(dict.fromkeys(url for e in evidence for url in (e["official_paper"],e["official_final_key"])))
        cap=(f"Verified previous-year nursing concepts | {', '.join(dict.fromkeys(q.exam for q in chosen))}\n\n"
             "These independently worded practice adaptations are based on authenticated official papers and final answer keys; not verbatim questions.\n"
             +sources+"\nOfficial paper and final key references:\n"+links+
             "\n\nSwipe for two answers, then comment A/B/C/D for the bonus Q3. Save and share for revision."
             f"\nFree practice: {nursing.URL} | {nursing.handle()}\nTelegram: https://t.me/sarkaripenursing"
             "\n#NursingOfficer #StaffNurse #PreviousYearQuestions "+nursing.HASHTAG)
        if len(cap)>2200: raise RuntimeError("Verified source caption exceeds platform limit.")
        metadata.update({"questions":[q.id for q in chosen],"stems":[q.stem_hash for q in chosen],"evidence":evidence})
        return chosen,slides,cap,metadata,evidence
    else:
        chosen,slides=choose(practice,ledger,h,day,reserved=reserved)
        metadata={"content_mode":"practice"}
        cap=caption(chosen,"")
    metadata.update({"questions":[q.id for q in chosen],"stems":[q.stem_hash for q in chosen],
              "evidence":[{"path":q.path,"exam":q.exam,"links":q.evidence,"difficulty":q.difficulty} for q in chosen]})
    return chosen,slides,cap,metadata,[q.__dict__ for q in chosen]

def prepare_scheduled_mcq_carousel(bank,ledger,day,root=ROOT):
    """Prepare the reviewed six-slide MCQ carousel, without publishing or changing slots.

    One of every three nominal dates asks an image-identification question when
    unused pinned first-party diagrams remain. Never re-use a used diagram or
    a held/future morning pair. The other dates use original nursing MCQs.
    """
    from image_questions import image_topic
    from paired_topics import future_pair_ids,reserved_pair_ids,reserved_pair_hashes,reserved_pair_stems
    from nursing_copy import does_not_disclose,MAX_CAPTION
    protected=future_pair_ids(ledger)|reserved_pair_ids(ledger)
    history=historical_stems(ledger,bank)|reserved_pair_stems(ledger)
    history.update(normalized_stem(q.stem) for q in bank if q.id in protected)
    history.update(normalized_stem(row["stem"]) for row in VERIFIED_ROWS)
    hashes=reserved_pair_hashes(ledger)
    # Original practice only; previous-year/recall formats and direct image bank
    # rows remain protected by their own existing reviewed paths.
    practice=[q for q in bank if q.id not in protected and q.stem_hash not in hashes
              and q.label=="NORCET-style practice" and q.exam==q.label
              and q.path!=IMAGE_BANK.as_posix() and q.evidence
              and all(u.startswith("https://") for u in q.evidence)]
    clinical=[q for q in practice if re.search(
        r"\b(?:nurse|nursing|patients?|clients?|care|infants?|children|child|newborns?|medicines?|infection|safety|procedures?|clinical|pregnancy|treatment|medication|blood pressure)\b",
        q.stem+" "+q.subject,re.I)]
    item=None
    initial=None
    if day.toordinal()%3==0:
        # A corrupt source/asset must fail closed. Only genuine exhaustion may
        # fall back to non-image reviewed practice.
        items=[candidate for candidate in load_images(root)
               if candidate.question.id not in protected and candidate.question.stem_hash not in hashes]
        # Rotate the initial reviewed subject as well as the date; the original
        # selector still checks every exact used ID, stem and asset pin.
        if items:
            offset=(day.toordinal()//3)%len(items)
            items=items[offset:]+items[:offset]
        try:
            item=choose_image(items,ledger,history,near_duplicate)
        except RuntimeError as exc:
            if str(exc)!="No unused reviewed image questions. No publication.": raise
            print("IMAGE_RESERVE_EXHAUSTED: using ordinary original MCQ practice.",flush=True)
        if item is not None:
            q=item.question
            topic=image_topic(item)
            initial=(q,[render_image_question(item,topic=topic),
                        theme.answer(2,1,q.label,q.letter,q.options["ABCD".index(q.letter)],
                                     simple_words(q.explanation),simple_words(q.tip),topic,difficulty=q.difficulty)])
    # The unchanged six-slide layout: Q1, answer, Q2, answer, Q3 comment, promo.
    # Reject and reselect the final challenge when its answer is inadvertently
    # named in an earlier question, answer or caption. No selected IDs are
    # consumed by this pure preparation step.
    selected=False
    for candidates in (clinical,practice):
        trial=list(candidates)
        for _ in range(12):
            try:
                chosen,slides=choose(trial,ledger,11 if item else 6,day,initial=initial,reserved=history)
            except RuntimeError as exc:
                if str(exc)=="No unused eligible classified questions." or re.fullmatch(
                        r"Insufficient unused, eligible (Easy|Medium|Difficult) questions that fit the design\. No publication\.",str(exc)):
                    break
                raise
            q1,q2,challenge=chosen
            topic=image_topic(item) if item else q1.subject
            prefix=f"🩺 {topic} | NORCET & Staff Nurse practice"
            if item: prefix+="\nLook at the original teaching diagram on slide 1."
            blocks=[]
            for i,q in enumerate(chosen[:2],1):
                answer=q.options["ABCD".index(q.letter)]
                blocks.append(f"Q{i}: {q.letter}. {answer}\n{simple_words(q.explanation)}\nRemember: {simple_words(q.tip)}")
            tail=(f"Comment your answer to Q3 (A, B, C or D) and tell us why.\n"
                  "Original nursing practice, not an official exam question. "
                  f"Free mock tests and practice: {nursing.URL} (link in bio).\n"
                  f"Follow {nursing.handle()} for daily practice.\n"
                  "Telegram: https://t.me/sarkaripenursing\n#NORCET #StaffNurse #NursingOfficer "+nursing.HASHTAG)
            links="\n".join(dict.fromkeys(u for q in chosen[:2] for u in q.evidence))
            cap=prefix+"\n\n"+"\n\n".join(blocks)+"\n\n"+tail
            with_links=cap+"\nSources:\n"+links
            if len(with_links)<=MAX_CAPTION and does_not_disclose(with_links,challenge): cap=with_links
            early=" ".join(" ".join((q.stem,*q.options,q.explanation,q.tip,q.subject)) for q in (q1,q2))
            if len(cap)<=MAX_CAPTION and does_not_disclose(cap,challenge) and does_not_disclose(early,challenge) and does_not_disclose(challenge.subject,challenge):
                selected=True
                break
            trial=[q for q in trial if q.id!=challenge.id]
        if selected: break
        if candidates is clinical:
            print("CLINICAL_MCQ_RESERVE_LOW: using broader reviewed original nursing knowledge.",flush=True)
    if not selected:
        raise RuntimeError("No distinct non-disclosed original nursing MCQ set with a readable caption.")
    evidence=[{"path":q.path,"exam":q.exam,"links":q.evidence,"difficulty":q.difficulty} for q in chosen]
    metadata={"content_mode":"image" if item else "practice","topic":topic,
              "questions":[q.id for q in chosen],"stems":[q.stem_hash for q in chosen],
              "content_generation":{"origin":"verified-bank"},"evidence":evidence}
    if item: metadata.update(image_id=item.question.id,image_asset=item.asset.as_posix(),image_asset_blob=item.asset_blob)
    if len(slides)!=theme.SLIDE_COUNT or any(im.size!=(1080,1350) for im in slides):
        raise RuntimeError("Invalid reviewed MCQ carousel dimensions.")
    # Public preview evidence is intentionally separate from private ledger
    # metadata. The unanswered item's semantic ID, options/key, rationale and
    # source path can disclose its answer even without the letter.
    public_evidence=[q.__dict__ for q in chosen[:2]]
    public_evidence.append({"role":"unanswered-challenge","stem_hash":chosen[2].stem_hash})
    return chosen,slides,cap,metadata,public_evidence


def prepare_slot(bank,ledger,h,day,root=ROOT,*,gemini=False,require_gemini=False,standalone=False):
    """Resolve exact date-effective nominal content; manual visual stays standalone."""
    if standalone:
        if h not in (6,13): raise ValueError("Unknown standalone carousel.")
    elif h not in carousel_hours(day): raise ValueError("No active carousel at this hour.")
    if not standalone and day>=SCHEDULE_CUTOVER and h==13:
        if require_gemini: raise RuntimeError("Scheduled MCQ uses the verified question bank; verify the concept slot instead.")
        return prepare_scheduled_mcq_carousel(bank,ledger,day,root)
    if not standalone and day>=SCHEDULE_CUTOVER and h==7:
        h=6
        standalone=True
    from education_schedule import prepare_education
    promo=theme.promo(theme.SLIDE_COUNT,stats_for(day))
    questions,slides,cap,metadata,evidence=prepare_education(bank,ledger,h,day,promo,near_duplicate,historical_stems,root,gemini=gemini,require_gemini=require_gemini,standalone=standalone)
    if (questions or metadata.get("questions")!=[] or metadata.get("stems")!=[]
            or len(slides)!=theme.SLIDE_COUNT or not all(im.size==(1080,1350) for im in slides)):
        raise RuntimeError("Educational carousel must contain five teaching cards and promo, no scored MCQ.")
    if metadata.get("content_mode")!={6:"concept",13:"image_concept",18:"revision"}[h]:
        raise RuntimeError("Unexpected educational slot content type.")
    identity=next((metadata.get(k) for k in ("concept_id","image_concept_id","revision_id") if metadata.get(k)),None)
    prior_ids={entry.get(k) for entry in ledger["slots"].values() for k in
               ("concept_id","image_concept_id","revision_id","concept_reel_id")}
    if not identity or identity in prior_ids: raise RuntimeError("Educational lesson identity already used or missing.")
    refs=metadata.get("evidence")
    if not isinstance(refs,list) or not refs or any(not x.get("links") or any(not isinstance(u,str) or not u.startswith("https://") for u in x["links"]) for x in refs):
        raise RuntimeError("Educational carousel lacks reviewed HTTPS evidence.")
    if h==6 and not standalone:
        from paired_topics import PAIRS
        pair=next((q for q in bank if q.id==metadata.get("paired_question_id")),None)
        held={v.get("paired_question_id") for v in ledger["slots"].values()}
        held_hashes={v.get("paired_stem_hash") for v in ledger["slots"].values()}
        held_stems={normalized_stem(v["paired_stem_text"]) for v in ledger["slots"].values() if v.get("paired_stem_text")}
        history=historical_stems(ledger,bank)|held_stems|{normalized_stem(row["stem"]) for row in VERIFIED_ROWS}
        if (pair is None or pair.id not in PAIRS.get(identity,()) or pair.difficulty!="Easy"
                or pair.id in held or pair.stem_hash in held_hashes or pair.id in ledger["used_ids"]
                or pair.stem_hash in ledger["used_stems"] or metadata.get("paired_stem_hash")!=pair.stem_hash
                or normalized_stem(metadata.get("paired_stem_text",""))!=normalized_stem(pair.stem)
                or any(near_duplicate(normalized_stem(pair.stem),old) for old in history)):
            raise RuntimeError("Morning concept lacks a fresh reviewed paired Reel question.")
    if not isinstance(cap,str) or not cap or len(cap)>2200:
        raise RuntimeError("Educational carousel caption failed verification.")
    return questions,slides,cap,metadata,evidence

def prepare_manual_carousel(bank,ledger,command,day,root=ROOT,*,gemini=False):
    """Fresh standalone content using reviewed sources and existing six-card brand."""
    if command==DSSSB_NOTICE_COMMAND:
        if day!=DSSSB_NOTICE_DAY: raise ValueError("One-off DSSSB notice date rejected.")
        from dsssb_notice import prepare_notice
        return prepare_notice()
    if command in ("concept","visual"):
        return prepare_slot(bank,ledger,6 if command=="concept" else 13,day,
                            root=root,gemini=gemini,standalone=True)
    if command!="mcq": raise ValueError("Not a manual carousel command.")
    # Never take a fact already held for a scheduled paired quiz.
    held_ids={v.get("paired_question_id") for v in ledger["slots"].values()}
    held_hashes={v.get("paired_stem_hash") for v in ledger["slots"].values()}
    held_stems={normalized_stem(v["paired_stem_text"]) for v in ledger["slots"].values() if v.get("paired_stem_text")}
    eligible=[q for q in bank if q.id not in held_ids and q.stem_hash not in held_hashes
              and not any(near_duplicate(normalized_stem(q.stem),old) for old in held_stems)]
    chosen,slides,cap,metadata,evidence=prepare_legacy_slot(eligible,ledger,6,day,root)
    # Reviewed bank is a safe fallback; approved Gemini MCQ drafting only supports one Easy
    # original source anchor per call, never rewriting distractors, keys or source provenance.
    if gemini:
        from daily_reel_publisher import gemini_draft
        from copy import deepcopy
        selected=list(chosen); origins=[]
        for i,q in enumerate(chosen):
            if q.difficulty!="Easy" or q.label!="NORCET-style practice" or q.exam!=q.label:
                origins.append({"origin":"verified-bank"}); continue
            simulated=deepcopy(ledger)
            remember_questions(simulated,[old for j,old in enumerate(selected) if j!=i],bank)
            draft,origin=gemini_draft(q,simulated,bank)
            if draft is not None:
                try:
                    pair=render(draft,i+1) if i<2 else [theme.question(5,3,draft.label,draft.stem,draft.options,draft.subject,challenge=True,difficulty=draft.difficulty)]
                except (AssertionError,ValueError):
                    origin={"origin":"verified-bank","reason":"draft does not fit carousel"}
                else:
                    slides[i*2:i*2+len(pair)]=pair
                    selected[i]=draft
            origins.append(origin)
        chosen=selected
        metadata.update(questions=[q.id for q in chosen],stems=[q.stem_hash for q in chosen],
                        question_generation=origins)
        cap=caption(chosen,"")
        evidence=[q.__dict__ for q in chosen]
    if len(slides)!=theme.SLIDE_COUNT or len(cap)>2200:
        raise RuntimeError("Manual MCQ carousel failed template validation.")
    return chosen,slides,cap,metadata,evidence

def write_media(slides,folder):
    if len(slides)!=theme.SLIDE_COUNT: raise RuntimeError("Expected exactly six carousel images.")
    folder.mkdir(parents=True,exist_ok=True)
    paths=[]
    for i,im in enumerate(slides,1):
        path=folder/f"{i}.jpg"
        im.save(path,quality=88,subsampling=0,optimize=True)
        if im.size!=(1080,1350) or path.stat().st_size>8_000_000: raise RuntimeError("Invalid carousel image.")
        paths.append(path)
    return paths

# Explicit migration pins checked against the durable ledger before six-slot cutover.
LEGACY_VERIFIED_CAROUSELS={
    "2026-12-28-06":("18137035277488796","https://www.instagram.com/p/DheOYyilVXD/"),
    "2026-12-28-10":("18009036591040272","https://www.instagram.com/p/DhezKdQjcrW/"),
    "2026-12-28-14":("18150761212587783","https://www.instagram.com/p/DhfFjBuD5ca/"),
}
def unresolved_publication(ledger):
    for key,entry in ledger["slots"].items():
        if entry.get("status")=="publishing": return True
        if entry.get("status")!="published": continue
        pair=(str(entry.get("media_id","")),entry.get("permalink"))
        if LEGACY_VERIFIED_CAROUSELS.get(key)==pair: continue
        kind="reel" if key.startswith("reel-") else "p"
        if (entry.get("permalink_verified") is not True or not pair[0].isdigit()
                or not isinstance(pair[1],str)
                or not re.fullmatch(r"https://(?:www\.)?instagram\.com/"+kind+r"/[A-Za-z0-9_-]+/?",pair[1])):
            return True
    return False

def check_carousel_checkout(root):
    sha=os.environ.get("GITHUB_SHA","")
    if (not re.fullmatch("[a-f0-9]{40}",sha) or run_git(root,"rev-parse","HEAD")!=sha
            or run_git(root,"ls-remote","--heads","origin","refs/heads/main").split()[:1]!=[sha]):
        raise RuntimeError("Carousel event did not check out exact current main.")

def authorized_carousel(now,*,initial=True):
    if (os.environ.get("GITHUB_REF")!="refs/heads/main" or os.environ.get("GITHUB_RUN_ATTEMPT")!="1"
            or os.environ.get("GITHUB_REPOSITORY")!="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
            or os.environ.get("GITHUB_REPOSITORY_ID")!="1471139370"):
        raise RuntimeError("Unexpected carousel runner context.")
    if os.environ.get("IG_PUBLISH_ENABLED","") not in ("","true"):
        raise RuntimeError("Live carousel paused.")
    event=os.environ.get("GITHUB_EVENT_NAME")
    if event=="schedule": return slot_for(now,os.environ.get("IG_CRON",""))
    if event=="issue_comment":
        manual=manual_event("nursing",now,initial=initial)
        if manual is not None:
            if manual.kind!="carousel": raise RuntimeError("Not a manual carousel command.")
            verify_live_manual(manual)
            return manual.key, manual.command
        mode,day,h=event_mode(now,check_live=True)
        if mode=="manual_once":
            # Validator pins date/window, owner, fresh immutable comment and run attempt.
            return "manual-carousel-2026-12-29", 13
        if mode!="recover": raise RuntimeError("Probe cannot publish.")
        return f"{day}-{h:02d}",h
    raise RuntimeError("Live carousel requires schedule or fresh owner recovery.")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,default=ROOT)
    ap.add_argument("--output",type=Path,default=Path("social-preview"))
    ap.add_argument("--dry-run",action="store_true")
    ap.add_argument("--verify-account",action="store_true")
    ap.add_argument("--verify-gemini",action="store_true",help="Read-only live Gemini concept preview; no posting")
    ap.add_argument("--publish-test",action="store_true")
    ap.add_argument("--slot",type=int,choices=sorted(set(SLOTS)|set(LEGACY_CRONS.values())),default=None)
    ap.add_argument("--date",type=dt.date.fromisoformat,default=None)
    opts=ap.parse_args(); now=dt.datetime.now(TZ)
    if sum((opts.verify_account,opts.dry_run,opts.publish_test,opts.verify_gemini))>1: raise RuntimeError("Choose exactly one run mode.")
    if opts.publish_test: raise RuntimeError("Historical bootstrap already completed; new tests are disabled.")
    if opts.verify_account:
        if (os.environ.get("GITHUB_EVENT_NAME")!="workflow_dispatch" or os.environ.get("GITHUB_REF")!="refs/heads/main"
                or os.environ.get("GITHUB_REPOSITORY")!="lazyinvestor1209/aiims-norcet-staff-nurse-resources"):
            raise RuntimeError("Account verification requires manual dispatch on main.")
        meta=connected_meta(); verify_nursing_account(meta)
        print("Read-only Meta authorization verified for "+nursing.handle()+"; no post created."); return
    bank=load_bank(opts.root)
    print(f"Eligible bank entries: {len(bank)}",flush=True)
    print("Classified bank entries: "+", ".join(f"{d}: {sum(q.difficulty==d for q in bank)}" for d in ("Easy","Medium","Difficult")),flush=True)
    if opts.dry_run or opts.verify_gemini:
        if opts.verify_gemini and (os.environ.get("GITHUB_EVENT_NAME")!="workflow_dispatch"
                or os.environ.get("GITHUB_REF")!="refs/heads/main"
                or os.environ.get("GITHUB_REPOSITORY")!="lazyinvestor1209/aiims-norcet-staff-nurse-resources"):
            raise RuntimeError("Gemini verification requires manual dispatch on main.")
        day=opts.date or now.date()
        hour=opts.slot if opts.slot is not None else carousel_hours(day)[0]
        chosen,images,cap,metadata,evidence=prepare_slot(bank,fresh_state(),hour,day,root=opts.root,
                gemini=opts.verify_gemini,require_gemini=opts.verify_gemini)
        write_media(images,opts.output)
        (opts.output/"caption.txt").write_text(cap)
        (opts.output/"evidence.json").write_text(json.dumps(evidence,indent=2))
        print("Rendered 6 preview images; no account mutation.")
        if opts.verify_gemini: print("GEMINI_VERIFIED: reviewed concept draft, no publishing or state mutation.")
        return
    slot,h=authorized_carousel(now)
    meta=connected_meta() # fail before any Git/Meta/media network work for missing configuration
    check_carousel_checkout(opts.root)
    repo_name=os.environ["GITHUB_REPOSITORY"]
    state=State(opts.root)
    try:
        if not test_confirmed(state.data):
            raise RuntimeError("Historical verified carousel bootstrap missing; no new test allowed.")
        if unresolved_publication(state.data):
            raise RuntimeError("Prior ambiguous or unverified publication must be reconciled manually.")
        occupied=existing_slot(state.data,slot)
        if occupied is not None:
            prior=state.data["slots"][occupied]
            print(f"Slot {slot} covered by {occupied} ({prior['status']}); will not publish again.")
            if prior["status"]!="published": raise RuntimeError("Prior incomplete/ambiguous slot must be reconciled manually.")
            return
        user=verify_nursing_account(meta)
        if h==DSSSB_NOTICE_COMMAND and nursing.current_username()!=nursing.NEW_USERNAME: raise RuntimeError("DSSSB notice requires exact current Nursing handle.")
        print("Verified exact Instagram account "+nursing.handle()+" before publication.")
        manual=manual_event("nursing",now) if isinstance(h,str) else None
        if manual is not None:
            chosen,images,cap,metadata,_=prepare_manual_carousel(bank,state.data,h,manual.created_at.astimezone(TZ).date(),root=opts.root,gemini=True)
        else:
            chosen,images,cap,metadata,_=prepare_slot(bank,state.data,h,dt.date.fromisoformat(slot[:10]) if re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{2}",slot) else now.date(),root=opts.root,gemini=True)
        verify_nursing_account(meta,user)
        if h==DSSSB_NOTICE_COMMAND and nursing.current_username()!=nursing.NEW_USERNAME: raise RuntimeError("DSSSB notice requires exact current Nursing handle.")
        if authorized_carousel(dt.datetime.now(TZ),initial=False)!=(slot,h): raise RuntimeError("Carousel authorization changed before reservation.")
        check_carousel_checkout(opts.root)
        entry={"status":"reserved",**metadata,"caption":cap,"permalink_verified":False}
        if manual is not None:
            entry.update(publishing_source="manual_comment",content_type=manual.command,
                         owner_comment_id=manual.comment_id,github_run_id=manual.run_id,
                         nominal_slot=False)
        if slot=="manual-carousel-2026-12-29":
            entry["manual_once"]=True
            entry["manual_date"]="2026-12-29"
        state.data["slots"][slot]=entry
        if chosen:
            remember_questions(state.data,chosen,bank)
            if manual is not None:
                # Reserve source as well as draft fingerprints to exclude both forever.
                anchors={q.id:q for q in bank}
                for q in chosen:
                    anchor=anchors[q.id]
                    if anchor.stem_hash not in state.data["used_stems"]:
                        state.data["used_stems"].append(anchor.stem_hash)
                    state.data["used_stem_texts"]=sorted(set(state.data["used_stem_texts"])|{normalized_stem(anchor.stem)})
        state.save("Reserve "+slot+" before sending media")
        hosted=TemporaryMedia(opts.root,slot,images)
        entry.update(media_ref=hosted.ref,media_commit=hosted.commit)
        state.save("Record exact temporary carousel media ref "+slot)
        urls=[f"https://raw.githubusercontent.com/{repo_name}/{hosted.commit}/{i}.jpg" for i in range(1,theme.SLIDE_COUNT+1)]
        validate_public_images(urls)
        container=meta.build(user,urls,cap)
        verify_nursing_account(meta,user)
        if h==DSSSB_NOTICE_COMMAND and nursing.current_username()!=nursing.NEW_USERNAME: raise RuntimeError("DSSSB notice requires exact current Nursing handle.")
        if authorized_carousel(dt.datetime.now(TZ),initial=False)!=(slot,h): raise RuntimeError("Carousel authorization changed before publish intent.")
        check_carousel_checkout(opts.root)
        # Durable write-ahead intent is mandatory before the only media_publish call.
        entry.update(status="publishing",creation_id=container,media_ref=hosted.ref)
        state.save("Record " + slot + " publish intent")
        if manual is not None or (os.environ.get("GITHUB_EVENT_NAME")=="issue_comment" and slot!="manual-carousel-2026-12-29"):
            # An edit/deletion after the durable intent must fail closed; retain the intent
            # for reconciliation and never mark it as a safe pre-intent failure.
            check_carousel_checkout(opts.root)
            if authorized_carousel(dt.datetime.now(TZ),initial=False)!=(slot,h):
                raise RuntimeError("Owner carousel authorization changed after intent.")
        media_id=meta.publish(user,container)
        entry.update(status="published",media_id=media_id)
        state.save("Record confirmed Instagram media " + slot)
        print(f"Published {slot}; Instagram media ID {media_id}.")
        permalink=meta.verified_permalink(media_id)
        entry.update(permalink=permalink,permalink_verified=True)
        state.save("Verify Instagram carousel permalink "+slot)
        print("Post:",permalink)
        try: hosted.remove_confirmed()
        except RuntimeError: print("Verified publication; temporary media cleanup failed.")
    finally: state.close()

if __name__=="__main__":
    main()
