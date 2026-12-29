// Reviewed recovery interfaces on main 48db37c26c432a84f965f13c36d0a1f913bb37bb.
// Changes to workflow or gate require explicit review and pin update.
export const REPO = "lazyinvestor1209/aiims-norcet-staff-nurse-resources";
export const REPO_ID = 1471139370;
export const OWNER = "lazyinvestor1209";
export const OWNER_ID = 360935507;
export const FIRST_MINUTE = 10;
// Last five-minute ticks +25/+60, with at most two minutes of wall-clock grace.
// The existing publisher still needs time for its gate and generation (15/20 min job limits).
export const LAST_MINUTE_SHORT = 27;
export const LAST_MINUTE_LONG = 62;
export const ASSET_IDS = Object.freeze({nursing:"17841425951616122",exams:"17841476010893269"});
const make = (id, account, issue, prefix, branch, kind, hours, workflow, workflowSha, gate, gateSha) =>
  Object.freeze({id, account, issue, prefix, branch, kind, hours:Object.freeze(hours), workflow, workflowSha, gate, gateSha});
export const ROUTES = Object.freeze([
  make("nursing-carousel", "nursing", 800, "recover", "sarkaripe-social-publisher-state",
    "carousel", [6,13,18], "sarkaripe-instagram-carousels.yml", "4bd3bcdc8976dcd45b3f042e5e2dcb9a730feaf4",
    "social_carousel/recovery_event.py", "c864ef3bf665748a815b86795910e1dc3e1ef1eb"),
  make("nursing-reel", "nursing", 820, "reel-recover", "sarkaripe-social-publisher-state",
    "reel", [7,20,22], "sarkaripe-instagram-daily-reels.yml", "14579bb92859014f1986fb70dc93e648ddf70de7",
    "social_carousel/daily_reel_event.py", "65ab69557f2ba932af43e8b4434e8a21d374e95a"),
  make("exams", "exams", 886, "exams-recover", "sarkaripe-exams-publisher-state",
    "mixed", [6,10,14,18], "sarkaripe-exams-instagram.yml", "5edff894d1d9a3a4c8c86beb37e0f8112c16358c",
    "social_exams/exams_recovery_event.py", "4a83ae3523175f26d974e3545b75d16cc7b1b9d3"),
]);
const SHA = /^[a-f0-9]{40}$/;
export function dueSlots(now) {
  if (!Number.isFinite(now)) return [];
  const istOffset = 330*60_000;
  const currentHour = Math.floor((now+istOffset)/3_600_000)*3_600_000-istOffset;
  // A long slot's +60 tick is in the next clock hour; keep the previous
  // nominal hour explicitly rather than silently dropping that recovery.
  return [currentHour,currentHour-3_600_000].flatMap(nominal => {
    const shifted = new Date(nominal+istOffset);
    const day = shifted.toISOString().slice(0,10);
    const hour = shifted.getUTCHours();
    const elapsed = (now-nominal)/60_000;
    return ROUTES.filter(r => r.hours.includes(hour)).flatMap(r => {
      const publishWindow=r.account==="nursing" && [6,7].includes(hour)?45:90;
      const latest=publishWindow===45?LAST_MINUTE_SHORT:LAST_MINUTE_LONG;
      if(elapsed<FIRST_MINUTE || elapsed>latest)return [];
      const hh=String(hour).padStart(2,"0");
      const nominalKey=r.account==="exams"?day+"-"+hh+"00":
        (r.kind==="reel"?"reel-":"")+day+"-"+hh;
      const recoveryKey=REPO_ID+":"+r.id+":"+nominalKey;
      return [{route:r,day,hour,nominal,nominalKey,recoveryKey,
        cutoff:nominal+latest*60_000,publishWindow,
        command:r.prefix+" "+day+" "+hh}];
    });
  });
}
export function isDue(slot,now) {
  return dueSlots(now).some(s=>s.recoveryKey===slot.recoveryKey);
}
export const isSha = value => typeof value==="string" && SHA.test(value);
