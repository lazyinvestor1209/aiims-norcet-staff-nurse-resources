import {dueSlots,isDue} from "./registry.mjs";
import {GitHub,Closed} from "./github.mjs";
import {slotStatus} from "./ledger.mjs";

const CRON="*/5 * * * *";
const INTERNAL="https://recovery.internal/run";
const result=(slot,status,extra={})=>({route:slot.route.id,slot:slot.nominalKey,status,...extra});
const stopped=error=>error instanceof Closed?error.code:"internal-error";
async function snapshot(github,slot,clock,prior=null) {
  if(!isDue(slot,clock()))throw new Closed("outside-fallback-window");
  await github.identity();
  const [main,state]=await Promise.all([github.ref("main"),github.ref(slot.route.branch)]);
  if(prior&&(main!==prior.main||state!==prior.state))throw new Closed("state-changed");
  const ledger=await github.ledger(slot.route.branch,state);
  const status=slotStatus(ledger,slot);
  if(status!=="missing")throw new Closed(status);
  const [,,,ids]=await Promise.all([github.variables(slot.route),github.issue(slot.route.issue),github.comments(slot),
    github.assertNoPrimary(slot,main,clock(),prior?.ids??null)]);
  return {main,state,ids};
}
// Durable "sending" is intentionally never reclaimed: a crash can occur at
// any point after the first write. Only the explicit catch path before POST
// can write stopped-before-post. A later tick may recheck that proof.
const MAX_PREPOST_CLAIMS=12;
const PREPOST_COOLDOWN=60_000;
function nextAttempt(prior,slot,now) {
  if(prior===undefined)return 1;
  if(!prior || prior.key!==slot.recoveryKey || prior.status!=="stopped-before-post")return 0;
  const at=Date.parse(prior.at),attempt=prior.attempt===undefined?1:prior.attempt;
  if(!Number.isFinite(at)||now-at<PREPOST_COOLDOWN||
     !Number.isSafeInteger(attempt)||attempt<1||attempt>=MAX_PREPOST_CLAIMS)return 0;
  return attempt+1;
}
async function claim(storage,slot,clock) {
  const attempt=await storage.transaction(async txn => {
    const now=clock();
    if(!isDue(slot,now))return 0;
    const number=nextAttempt(await txn.get("claim"),slot,now);
    if(!number)return 0;
    await txn.put("claim",{key:slot.recoveryKey,status:"sending",attempt:number,at:new Date(now).toISOString()});
    return number;
  });
  if(attempt)await storage.sync();
  return attempt;
}

export async function runRecovery({slot,github,storage,clock=Date.now,armed=false}) {
  let attempt=0,postAttempted=false;
  try {
    if(!isDue(slot,clock()))return result(slot,"outside-fallback-window");
    if(armed&&!nextAttempt(await storage.get("claim"),slot,clock()))return result(slot,"already-claimed");
    const first=await snapshot(github,slot,clock);
    if(!armed)return result(slot,"audit-would-recover");
    // Re-read independent live state before taking an atomic, durable claim.
    const second=await snapshot(github,slot,clock,first);
    if(first.main!==second.main||first.state!==second.state)throw new Closed("state-changed");
    if(!isDue(slot,clock()))throw new Closed("outside-fallback-window");
    attempt=await claim(storage,slot,clock);
    if(!attempt)return result(slot,isDue(slot,clock())?"already-claimed":"outside-fallback-window");
    // Last readback checks mutable opt-in/pause, issue and comment state plus
    // both refs, immediately before sending the single exact recovery command.
    await github.identity();
    const [main,state]=await Promise.all([github.ref("main"),github.ref(slot.route.branch),
      github.variables(slot.route),github.issue(slot.route.issue),github.comments(slot),
      github.assertNoPrimary(slot,second.main,clock(),second.ids)]);
    if(main!==second.main||state!==second.state)throw new Closed("state-changed");
    if(!isDue(slot,clock()))throw new Closed("outside-fallback-window");
    postAttempted=true;
    const commentId=await github.postRecovery(slot,clock);
    await storage.put("claim",{key:slot.recoveryKey,status:"sent",attempt,commentId,at:new Date(clock()).toISOString()});
    await storage.sync();
    return result(slot,"recovery-comment-confirmed",{commentId});
  } catch(error) {
    const code=stopped(error);
    // A transport/response/writeback error after POST is not proof of absence.
    // The durable claim remains occupied forever for this slot.
    if(attempt) {
      try {
        await storage.put("claim",{key:slot.recoveryKey,status:postAttempted?"uncertain":"stopped-before-post",
          reason:code,attempt,at:new Date(clock()).toISOString()});
        await storage.sync();
      } catch { /* original sending claim remains authoritative; never retry */ }
    }
    return result(slot,postAttempted?"comment-outcome-unknown":code);
  }
}
export class RecoveryCoordinator {
  constructor(ctx,env) { this.ctx=ctx;this.env=env; }
  async fetch(request) {
    if(request.url!==INTERNAL||request.method!=="POST")return new Response("Not found",{status:404});
    try {
      const raw=await request.text();
      if(raw.length>256)return new Response("Bad request",{status:400});
      const body=JSON.parse(raw);
      if(!body||Object.keys(body).length!==1||typeof body.key!=="string")return new Response("Bad request",{status:400});
      const slot=dueSlots(Date.now()).find(s=>s.recoveryKey===body.key);
      if(!slot)return Response.json({status:"outside-fallback-window"});
      let outcome;
      try {
        const github=new GitHub(this.env.GH_RECOVERY_TOKEN);
        outcome=await runRecovery({slot,github,storage:this.ctx.storage,armed:this.env.RECOVERY_ARMED==="true"});
      } catch(error) { outcome=result(slot,stopped(error)); }
      // Log only fixed route/slot/status and confirmed numeric comment ID.
      console.log(JSON.stringify(outcome));
      return Response.json(outcome);
    } catch {return new Response("Bad request",{status:400});}
  }
}
export default {
  async fetch() { return new Response("Not found",{status:404}); },
  async scheduled(controller,env) {
    if(controller.cron!==CRON)return [];
    const scheduled=dueSlots(controller.scheduledTime);
    const due=scheduled.filter(slot=>isDue(slot,Date.now()));
    // Cron entrypoint is intentionally lightweight: network and data parsing
    // occur inside the SQLite-backed Durable Object, not the 10ms Free Cron.
    return Promise.all(due.map(async slot=>{
      try {
        const id=env.RECOVERY_COORDINATOR.idFromName(slot.recoveryKey);
        const response=await env.RECOVERY_COORDINATOR.get(id).fetch(INTERNAL,{method:"POST",
          headers:{"content-type":"application/json"},body:JSON.stringify({key:slot.recoveryKey})});
        if(!response.ok)throw new Error("coordinator-unavailable");
        return await response.json();
      } catch {
        const fallback=result(slot,"coordinator-unavailable");
        console.log(JSON.stringify(fallback));return fallback;
      }
    }));
  }
};
