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
  if (account==="nursing") return /^reel-(?:\d{4}-\d\d-\d\d)-(?:07|20|22|manual-nursing-[1-9]\d*)$/.test(key);
  const id=e.comment_id;
  return Number.isSafeInteger(id) && id>0 &&
    new RegExp("^\\d{4}-\\d\\d-\\d\\d-manual-exams-"+id+"$").test(key) &&
    e.trigger==="owner_manual" && e.publishing_source==="owner_manual" &&
    Object.hasOwn(EXAM_KINDS,e.content_type) && e.kind===EXAM_KINDS[e.content_type] && digits(e.workflow_run);
}
export function slotStatus(ledger,slot) {
  const {account}=slot.route;
  if (!obj(ledger) || ledger.version!==1 || !obj(ledger.slots) ||
      !Array.isArray(ledger.used_ids) || !Array.isArray(ledger.used_stems) ||
      (account==="exams" && ledger.account!=="sarkaripe.exams")) return "ledger-invalid";
  const keys=[slot.nominalKey];
  if (account==="exams") keys.push(slot.nominalKey.slice(0,-2)+"30");
  if (account==="nursing" && slot.nominalKey==="2026-12-28-11") keys.push("2026-12-28-10");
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
      if (slot.hour===7) {
        const parent=ledger.slots[slot.day+"-06"];
        if (!verified(slot.day+"-06",parent,account) || parent.permalink_verified!==true ||
            parent.content_mode!=="concept" || !parent.concept_id || !parent.paired_question_id ||
            !parent.paired_stem_text || !/^[a-f0-9]{64}$/.test(parent.paired_stem_hash??"")) return "paired-parent-missing";
      }
    }
  }
  return "missing";
}
