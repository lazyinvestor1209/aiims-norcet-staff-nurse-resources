import test from "node:test";
import assert from "node:assert/strict";
import {dispatch,LIVE_DISPATCH} from "./workflow_dispatch.mjs";
const release={mode:"offline-fixture",account:"nursing",issue_id:123,head:"a".repeat(40),contract_sha256:"b".repeat(64),route_map_sha256:"c".repeat(64),schedule_sha256:"d".repeat(64),release_at:"2027-01-03T12:00:00Z"};
const intent={account:release.account,issue_id:release.issue_id,head:release.head,contract_sha256:release.contract_sha256,route_map_sha256:release.route_map_sha256,schedule_sha256:release.schedule_sha256,day:"2027-01-03",hour:19,repo_id:1471139370,owner_id:360935507,route_id:"nursing-reel",issue_number:820,request_id:"e".repeat(32),idempotency_key:["nursing","1471139370:nursing-reel:reel-2027-01-03-19",release.contract_sha256,release.route_map_sha256].join("|")};
function fixture(mode){
 const map=new Map();let posts=0;return {storage:{transaction:async fn=>fn({get:async k=>map.get(k),put:async(k,v)=>map.set(k,v)})},
 http:async(method,path,body)=>{if(method==="GET")return {status:200,body:{ref:"refs/heads/main",object:{sha:mode==="drift"?"f".repeat(40):release.head}}};posts++;assert.match(path,/recurring-reel.yml\/dispatches$/);assert.equal(body.ref,"main");if(mode==="timeout")throw Error("lost");return {status:mode==="rejected"?403:204};},posts:()=>posts};
}
const now=Date.parse("2027-01-03T13:45:00Z");
test("single dispatch and not run proof",async()=>{const f=fixture();assert.equal(LIVE_DISPATCH,false);assert.equal((await dispatch(intent,release,now,f.storage,f.http)).status,"dispatch-accepted-not-run-proof");await dispatch({...intent,request_id:"f".repeat(32)},release,now,f.storage,f.http);assert.equal(f.posts(),1)});
test("ambiguous or rejected no replay",async()=>{for(const mode of ["timeout","rejected"]){const f=fixture(mode);await dispatch(intent,release,now,f.storage,f.http);await dispatch(intent,release,now,f.storage,f.http);assert.equal(f.posts(),1)}});
test("no due, old hour, or drift post",async()=>{const f=fixture("drift");for(const i of [intent,{...intent,hour:20},{...intent,hour:10}])await assert.rejects(dispatch(i,release,now,f.storage,f.http));await assert.rejects(dispatch(intent,release,now-600000,f.storage,f.http));assert.equal(f.posts(),0)});
