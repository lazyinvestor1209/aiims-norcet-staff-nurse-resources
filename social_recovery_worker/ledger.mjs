import {ROUTES,routeHours,requiresPairedParent} from "./registry.mjs";
// Mirror the existing publisher's explicit legacy exceptions and bootstrap.
const LEGACY = Object.freeze({
  "2026-12-28-06":["18137035277488796","https://www.instagram.com/p/DheOYyilVXD/"],
  "2026-12-28-10":["18009036591040272","https://www.instagram.com/p/DhezKdQjcrW/"],
  "2026-12-28-14":["18150761212587783","https://www.instagram.com/p/DhfFjBuD5ca/"]
});
const EXAM_KINDS = {mcq:"carousel",concept:"carousel",visual:"carousel",quiz:"mcq_reel",reel:"concept_reel"};
const obj = x => x && typeof x==="object" && !Array.isArray(x);
const digits = x => typeof x==="string" && /^[1-9][0-9]*$/.test(x);
const noIntent = e => !["creation_id","media_id","permalink","verified_at"].some(k=>Object.hasOwn(e,k));
export function verified(slot,e,account) {
  if (!obj(e) || e.status!=="published" || !digits(e.media_id)) return false;
  if (account==="nursing" && LEGACY[slot]?.[0]===e.media_id && LEGACY[slot]?.[1]===e.permalink) return true;
  if (e.permalink_verified!==true || typeof e.permalink!=="string") return false;
  const reel=account==="exams" ? ["concept_reel","mcq_reel"].includes(e.kind) : slot.startsWith("reel-");
  return new RegExp("^https://(?:www\\.)?instagram\\.com/"+(reel?"reel":"p")+"/[A-Za-z0-9_-]+/?$").test(e.permalink);
}
function knownFailure(key,e,account) {
  if (e.status!=="failed_before_publish" || e.failure_stage!=="before_publish_intent" ||
      !noIntent(e) || (e.permalink_verified??false)!==false) return false;
  if (account==="nursing") {
    if(/^reel-\d{4}-\d\d-\d\d-manual-nursing-[1-9]\d*$/.test(key))return true;
    const match=/^reel-(\d{4}-\d\d-\d\d)-(\d\d)$/.exec(key);
    const day=match?.[1],stamp=Date.parse((day??"")+"T00:00:00Z");
    return !!match&&Number.isFinite(stamp)&&new Date(stamp).toISOString().slice(0,10)===day&&routeHours(ROUTES.find(r=>r.id==="nursing-reel"),match[1]).includes(Number(match[2]));
  }
  const id=e.comment_id;
  return Number.isSafeInteger(id) && id>0 &&
    new RegExp("^\\d{4}-\\d\\d-\\d\\d-manual-exams-"+id+"$").test(key) &&
    e.trigger==="owner_manual" && e.publishing_source==="owner_manual" &&
    Object.hasOwn(EXAM_KINDS,e.content_type) && e.kind===EXAM_KINDS[e.content_type] && digits(e.workflow_run);
}
const isoDay=x=>typeof x==="string"&&/^\d{4}-\d\d-\d\d$/.test(x)&&Number.isFinite(Date.parse(x+"T00:00:00Z"))&&new Date(x+"T00:00:00Z").toISOString().slice(0,10)===x;
const reservation=e=>obj(e)&&Object.keys(e).length===7&&e.model==="gemini-3.8-flash-lite-tts"&&e.voice==="Kore"&&[1,3].includes(e.calls)&&isoDay(e.provider_day)&&typeof e.reserved_at==="string"&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|\+00:00)$/.test(e.reserved_at)&&Number.isFinite(Date.parse(e.reserved_at))&&digits(e.workflow_run)&&e.status==="reserved";
export function slotStatus(ledger,slot) {
  const {account}=slot.route;
  if (!obj(ledger) || ledger.version!==1 || !obj(ledger.slots) ||
      !Array.isArray(ledger.used_ids) || !Array.isArray(ledger.used_stems) ||
      (account==="exams" && ledger.account!=="sarkaripe.exams")) return "ledger-invalid";
  const keys=[slot.nominalKey];
  if (account==="exams") keys.push(slot.nominalKey.slice(0,-2)+"30");
  if (account==="nursing" && slot.nominalKey==="2026-12-28-11") keys.push("2026-12-28-10");
  // A durable TTS reservation is potential expenditure, never publish proof.
  // A verified publication takes precedence; no retry/comment may follow an unresolved attempt.
  const voice=Object.hasOwn(ledger,"voice_attempts")?ledger.voice_attempts:{};
  for(const key of keys)if(verified(key,ledger.slots[key],account))return "already-published";
  if(!obj(voice))return "ledger-invalid";
  const totals={};
  for(const [key,e] of Object.entries(voice)){
    const m=(account==="nursing"?/^(?:reel-)?(\d{4}-\d\d-\d\d)-(?:\d\d|manual-nursing-[1-9]\d*)$/:/^(\d{4}-\d\d-\d\d)-(?:\d{4}|manual-exams-[1-9]\d*|extra)$/).exec(key);
    if(!m||!isoDay(m[1])||!reservation(e))return "ledger-invalid";
    const parts=new Intl.DateTimeFormat("en-CA",{timeZone:"America/Los_Angeles",year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(new Date(e.reserved_at));
    const ymd=["year","month","day"].map(t=>parts.find(p=>p.type===t)?.value).join("-");
    if(ymd!==e.provider_day)return "ledger-invalid";
    totals[e.provider_day]=(totals[e.provider_day]??0)+e.calls;
    if(totals[e.provider_day]>7)return "ledger-invalid";
  }
  const voiceKeys=account==="nursing"?[...keys,...keys.map(k=>k.startsWith("reel-")?k.slice(5):"reel-"+k)]:keys;
  if(voiceKeys.some(k=>Object.hasOwn(voice,k)))return "voice-attempt-pending";
  // Nominal cross-kind aliases cannot authorize a duplicate. Only the scheduled kind can prove completion.
  if(account==="nursing"){
    const other=slot.nominalKey.startsWith("reel-")?slot.nominalKey.slice(5):"reel-"+slot.nominalKey;
    if(Object.hasOwn(ledger.slots,other))return "slot-occupied";
  }
  for (const key of keys) if(Object.hasOwn(ledger.slots,key))
    return verified(key,ledger.slots[key],account)?"already-published":knownFailure(key,ledger.slots[key],account)?"slot-known-preintent-failure":"slot-occupied";
  for (const [key,entry] of Object.entries(ledger.slots)) {
    if (!obj(entry) || (!verified(key,entry,account) && !knownFailure(key,entry,account)))
      return "unresolved-ledger";
  }
  if (account==="nursing") {
    const boot=ledger.slots[ledger.test_slot];
    if (!verified(ledger.test_slot??"",boot,account) || boot.test_verified!==true) return "bootstrap-missing";
    if (slot.route.kind==="reel") {
      const test=ledger.slots["reel-test-2026-12-28"];
      if (!verified("reel-test-2026-12-28",test,account) || test.content_mode!=="reel_test") return "bootstrap-missing";
      if (requiresPairedParent(slot.day,slot.hour)) {
        const parent=ledger.slots[slot.day+"-06"];
        if (!verified(slot.day+"-06",parent,account) || parent.permalink_verified!==true ||
            parent.content_mode!=="concept" || !parent.concept_id || !parent.paired_question_id ||
            !parent.paired_stem_text || !/^[a-f0-9]{64}$/.test(parent.paired_stem_hash??"")) return "paired-parent-missing";
      }
    }
  }
  return "missing";
}
