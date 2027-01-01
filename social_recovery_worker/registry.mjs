// Reviewed recovery interfaces on main 48db37c26c432a84f965f13c36d0a1f913bb37bb.
// Changes to workflow or gate require explicit review and pin update.
export const REPO = "lazyinvestor1209/aiims-norcet-staff-nurse-resources";
export const REPO_ID = 1471139370;
export const OWNER = "lazyinvestor1209";
export const OWNER_ID = 360935507;
export const FIRST_MINUTE = 10;
// Permanent catch-up starts at the owner-approved current IST cutover; no expiry.
export const CUTOVER_DAY = "2026-12-30";
export const CUTOVER = Date.parse(CUTOVER_DAY+"T00:00:00+05:30");
// The old nominal schedule stays authoritative through 30 December, including catch-up.
export const SCHEDULE_CUTOVER_DAY = "2026-12-31";
export const THREE_REELS_CUTOVER_DAY = "2027-01-01";
// Match both held publisher VOICE_RELEASE_DATE constants.
export const VOICE_RELEASE_DAY = "9999-12-31";
// Temporary quality hold applies to actual IST day, never rewrites slot keys.
export const QUALITY_HOLD_DAY="2027-01-02";
export const QUALITY_HOLD=Date.parse(QUALITY_HOLD_DAY+"T00:00:00+05:30");
// Explicit owner request at 13:09 IST on this single cutover day, not an
// expiry, recurring exception, publication claim, or mutable scheduler input.
export const OWNER_WAIVERS=Object.freeze({
 "1471139370:exams:2026-12-30-0600":"owner-requested-no-backfill-2026-12-30",
 "1471139370:exams:2026-12-30-1000":"owner-requested-no-backfill-2026-12-30"
});
export function ownerWaiver(slot){const exact=slotFromKey(slot?.recoveryKey);return exact&&exact.nominal===slot.nominal&&Object.hasOwn(OWNER_WAIVERS,exact.recoveryKey)?OWNER_WAIVERS[exact.recoveryKey]:null}
export const HELPER_SHA = "3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6";
export const ASSET_IDS = Object.freeze({nursing:"17841425951616122",exams:"17841476010893269"});
const make = (id, account, issue, prefix, branch, kind, legacyHours, middleHours, hours, workflow, workflowSha, gate, gateSha) =>
  Object.freeze({id, account, issue, prefix, branch, kind, legacyHours:Object.freeze(legacyHours), middleHours:Object.freeze(middleHours), hours:Object.freeze(hours), workflow, workflowSha, gate, gateSha});
export const ROUTES = Object.freeze([
  make("nursing-carousel", "nursing", 800, "recover", "sarkaripe-social-publisher-state",
    "carousel", [6,13,18], [7,13], [10], "sarkaripe-instagram-carousels.yml", "805a02be1de2ae81efdad40277215912fa5e7e69",
    "social_carousel/recovery_event.py", "9766cdc595d6df05359acd52243162776fd08dea"),
  make("nursing-reel", "nursing", 820, "reel-recover", "sarkaripe-social-publisher-state",
    "reel", [7,20,22], [6,18,20,22], [6,16,20], "sarkaripe-instagram-daily-reels.yml", "5372392e93b73e96f8ac59796ee6145351621c6b",
    "social_carousel/daily_reel_event.py", "86093532a0fcd0052470825b8f540fcaae3f447e"),
  make("exams", "exams", 886, "exams-recover", "sarkaripe-exams-publisher-state",
    "mixed", [6,10,14,18], [6,10,14,18,20,22], [6,10,16,20], "sarkaripe-exams-instagram.yml", "8292940dea6058556451fe6a6f62565e1dff12cd",
    "social_exams/exams_recovery_event.py", "12886b23be2b605ec1d1a4258aeeb43dccbf1fe7"),
]);
const SHA = /^[a-f0-9]{40}$/;
const OFFSET=330*60_000,DAY_MS=86_400_000;
export const ACCOUNTS=Object.freeze(["nursing","exams"]);
export const routeHours=(route,day)=>day<SCHEDULE_CUTOVER_DAY?route.legacyHours:day<THREE_REELS_CUTOVER_DAY?route.middleHours:route.hours;
export function voiceRequired(slot,now){
  if(!Number.isFinite(now))throw new Error("voice-clock-invalid");
  const actualDay=new Date(now+OFFSET).toISOString().slice(0,10);
  if(actualDay<THREE_REELS_CUTOVER_DAY||actualDay<VOICE_RELEASE_DAY)return false;
  if(slot.route.account==="nursing")return slot.route.kind==="reel";
  return (slot.day<SCHEDULE_CUTOVER_DAY?[10,18]:slot.day<THREE_REELS_CUTOVER_DAY?[6,18,20,22]:[6,16,20]).includes(slot.hour);
}
export const requiresPairedParent=(day,hour)=>day<SCHEDULE_CUTOVER_DAY&&hour===7;
function slotFor(route,day,hour){
  const hh=String(hour).padStart(2,"0");
  const nominal=Date.parse(day+"T"+hh+":00:00+05:30");
  if(!Number.isFinite(nominal)||new Date(nominal+OFFSET).toISOString().slice(0,10)!==day||nominal<CUTOVER||!routeHours(route,day).includes(hour))return null;
  const nominalKey=route.account==="exams"?day+"-"+hh+"00":(route.kind==="reel"?"reel-":"")+day+"-"+hh;
  return {route,day,hour,nominal,nominalKey,recoveryKey:REPO_ID+":"+route.id+":"+nominalKey,
    publishWindow:route.account==="nursing"&&[6,7].includes(hour)?45:90,command:route.prefix+" "+day+" "+hh};
}
export function slotFromKey(key){
 if(typeof key!=="string")return null;
 const parts=key.split(":");
 if(parts.length!==3||parts[0]!==String(REPO_ID))return null;
 const route=ROUTES.find(r=>r.id===parts[1]);
 if(!route)return null;
 const match=/^(?:reel-)?(\d{4}-\d{2}-\d{2})-(\d\d)(?:00)?$/.exec(parts[2]);
 if(!match)return null;
 const slot=slotFor(route,match[1],Number(match[2]));
 return slot?.recoveryKey===key?slot:null;
}
export function isDue(slot,now){
 const exact=slotFromKey(slot?.recoveryKey);
 return !!exact&&Number.isFinite(now)&&exact.nominal===slot.nominal&&now>=exact.nominal+FIRST_MINUTE*60_000;
}
// A nominal Reel stays historically addressable but may not be recovered
// after the temporary quality hold. An exact published ledger still wins.
// This mirrors the publisher's date-effective format lookup.
export function qualityHeld(slot,now){
 const exact=slotFromKey(slot?.recoveryKey);
 if(!exact || exact.nominal!==slot.nominal || !Number.isFinite(now))return false;
 if(now<QUALITY_HOLD)return false;
 if(exact.route.kind==="reel")return true;
 if(exact.route.kind==="carousel")return false;
 const carousel=exact.day<SCHEDULE_CUTOVER_DAY?[6,14]:exact.day<THREE_REELS_CUTOVER_DAY?[10,14]:[10];
 return !carousel.includes(exact.hour);
}
// Bounded chronological enumeration. Cursor is the inclusive next nominal
// timestamp; only durable ledger-verified publication advances it.
export function catchupSlots(account,from,now,limit=32){
 if(!ACCOUNTS.includes(account)||!Number.isFinite(from)||from<CUTOVER||!Number.isFinite(now)||from>now||!Number.isSafeInteger(limit)||limit<1||limit>32)return [];
 const slots=[],routes=ROUTES.filter(r=>r.account===account);
 for(let start=Math.floor((from+OFFSET)/DAY_MS)*DAY_MS-OFFSET;start<=now&&slots.length<limit;start+=DAY_MS){
  const day=new Date(start+OFFSET).toISOString().slice(0,10);
  for(const slot of routes.flatMap(r=>routeHours(r,day).map(h=>slotFor(r,day,h))).filter(Boolean).sort((a,b)=>a.nominal-b.nominal)){
   if(slot.nominal>=from&&isDue(slot,now))slots.push(slot);
   if(slots.length===limit)break;
  }
 }
 return slots;
}
export function dueSlots(now){
 if(!Number.isFinite(now))return [];
 const start=Math.floor((now+OFFSET)/DAY_MS)*DAY_MS-OFFSET;
 return ACCOUNTS.flatMap(a=>catchupSlots(a,Math.max(start,CUTOVER),now));
}
export const isSha = value => typeof value==="string" && SHA.test(value);
