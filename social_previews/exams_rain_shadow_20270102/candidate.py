"""Reviewed static evergreen source fallback; original native frames, no current news claim."""
import datetime as dt,json
from hashlib import sha256
from pathlib import Path
ROOT=Path(__file__).resolve().parent
class CandidateError(RuntimeError):pass
IDENTITY="western-ghats-rain-shadow-orographic-rain-v1"
SOURCE_ID="exams.geo.western-ghats-rain-shadow.ncert.v1"
def canonical(x):return sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def manifest():
    m=json.loads((ROOT/"manifest.json").read_text())
    if not (m["account"]=="exams" and m["category"]=="exam_concept" and m["identity"]==IDENTITY and m["source_id"]==SOURCE_ID
      and m["source_reviewed"] is True and m["source_review"]["prior_receipt_sha256"]=="9aca874f4c866496760eab9ea37a37d6fe285656088fb95d4c1cd353731f9c3e"
      and m["source_review"]["ncert_pdf_full_hash_claimed"] is False and m["source_review"]["imd_pdf_byte_receipt"]["sha256"]=="c428db99043a5605a4a739a3bc321478440c7b48f6dc2367f25f4e1decb9bdd3" and m["official_url"]=="https://www.ncert.nic.in/textbook/pdf/kegy104.pdf#page=9"
      and m["transcript_sha256"]=="36f360624ef2d8718fb58895e2da39203ab381a1f101d1ec9d64acc0ee65ffde"==sha256(m["transcript"].encode()).hexdigest()
      and m["normalized_content_sha256"]=="4f99811a620c7dd46f2e9fcd1f2fe49bc411a0eb5dfd4524d0a81f7232f70636"==canonical(m["facts"])
      and m["scene_plan_sha256"]=="db2a28196f4b3f94f0868fd0713201efb02cb0c21c0b05e3f71926c599ea6795"==canonical(m["sections"])
      and m["caption_sha256"]=="08c7b438e144dd5dae5a9720a1cb99043a2438787e52e6fd486560c668001860"==sha256(m["caption"].encode()).hexdigest()
      and " ".join(s["script"] for s in m["sections"])==m["transcript"] and len(m["sections"])==4):
        raise CandidateError("GHATS_MANIFEST_PIN_MISMATCH")
    return m
def current_eligible(now,previous_identities,*,correction_review_passed):
    # This static educational fact review is not a fresh check of any news.
    if now.tzinfo is None or type(previous_identities) not in (tuple,list,set) or any(not isinstance(i,str) for i in previous_identities):
        raise CandidateError("GHATS_SOURCE_SCOPE")
    if not correction_review_passed:raise CandidateError("GHATS_INDEPENDENT_REVIEW_REQUIRED")
    m=manifest()
    if IDENTITY in previous_identities or SOURCE_ID in previous_identities:raise CandidateError("GHATS_ALREADY_USED")
    return {"identity":IDENTITY,"account":"exams","category":"exam_concept","official_url":m["official_url"],
         "source_reviewed":True,"facts":m["facts"],"normalized_content_sha256":m["normalized_content_sha256"],
         "evergreen_reviewed_static":True,"source_review":m["source_review"]}
def frame_source(width=720):
    if width!=720:raise CandidateError("GHATS_NATIVE_WIDTH_UNSUPPORTED")
    from . import renderer
    m=manifest()
    def frame(scene,progress):
        if type(scene) is not int or not 0<=scene<len(m["sections"]) or not 0<=progress<=1:raise CandidateError("GHATS_FRAME_SCOPE")
        return renderer.render_frame(scene,progress*renderer.durations[scene])
    return m,frame,renderer
