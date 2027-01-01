/* Same-origin digest-bound small Railway inventory and lazy full paper. */
(function(g){
'use strict';
const D=g.JustMockAIRailwayData,need=(x,m)=>{if(!x)throw Error(m)},hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
async function bytes(name,max){
 const url=new URL('./'+name,document.baseURI);need(url.origin===location.origin,'Invalid Railway asset origin');
 const r=await fetch(url,{cache:'no-cache',redirect:'error'});need(r.ok,'Railway content unavailable');
 const len=Number(r.headers.get('content-length'));need(!len||len<=max,'Railway content too large');
 const reader=r.body?.getReader();need(reader,'Railway stream unavailable');const chunks=[];let size=0;
 try{for(;;){const x=await reader.read();if(x.done)break;size+=x.value.length;need(size<=max,'Railway asset overflow');chunks.push(x.value)}}finally{await reader.cancel().catch(()=>{})}
 const result=new Uint8Array(size);let offset=0;for(const c of chunks){result.set(c,offset);offset+=c.length}return result;
}
const decode=b=>JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b));
const sha=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
let pending=null;
function manifest(){if(!pending)pending=(async()=>{const m=D.validateSummary(decode(await bytes('railway-manifest.json',65536)));need(hex(m.catalogDigest)&&Number.isSafeInteger(m.catalogBytes)&&m.catalogBytes>0&&m.catalogBytes<=16*1024*1024,'Invalid Railway manifest digest');for(const x of m.mocks)need(x.seriesHref==='./railway/mock-tests/'+x.id+'/'&&x.correctMarks===1&&x.penalty===1/3&&x.stage==='Level 1 CBT'&&x.mockDifficulty?.reviewed===true&&/^L[1-6]$/.test(x.mockDifficulty.level)&&['medium','high'].includes(x.mockDifficulty.confidence),'Invalid Railway summary');return m})().catch(e=>{pending=null;throw e});return pending}
async function catalog(m){const b=await bytes('railway-catalog.json',m.catalogBytes);need(b.length===m.catalogBytes&&await sha(b)===m.catalogDigest,'Railway catalog digest mismatch');const d=D.validate(decode(b));need(d.questionCount===m.questionCount&&d.mocks.length===m.mocks.length,'Railway catalog count mismatch');for(const x of m.mocks){const row=d.mocks.find(v=>v.id===x.id);need(row&&['title','profileId','questions','minutes','languages','mockDifficulty'].every(k=>JSON.stringify(row[k])===JSON.stringify(x[k])),'Railway catalog identity mismatch')}return d}
g.JustMockAIRailwaySource=Object.freeze({manifest,catalog});
})(window);
