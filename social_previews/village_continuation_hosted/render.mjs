// Held independent visual renderer. Only loopback file traffic; no provider/Meta.
import {createServer} from 'node:http';
import {readFile,writeFile,mkdir,mkdtemp,rm,access} from 'node:fs/promises';
import {createReadStream} from 'node:fs';
import {tmpdir} from 'node:os';
import {resolve,join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawn,execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {once} from 'node:events';
const dir=dirname(fileURLToPath(import.meta.url));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const hash=b=>createHash('sha256').update(b).digest('hex');
const [startArg,endArg,outArg]=process.argv.slice(2);
const start=Number(startArg),end=Number(endArg),out=resolve(outArg??'');
if(!Number.isInteger(start)||!Number.isInteger(end)||start<0||end>1440||end<=start||end-start>360||!outArg)throw Error('bounded start,end and new output required');
if(typeof WebSocket!=='function')throw Error('Node 22+ native WebSocket required');
await mkdir(out,{recursive:false});
const html='<!doctype html><meta charset="UTF-8"><style>html,body,canvas{margin:0;width:1280px;height:720px;display:block;overflow:hidden}</style><script type="importmap">{"imports":{"three":"/three/three.module.js"}}</script><script type="module" src="/scene.mjs"></script>';
const allow=new Map([
 ['/scene.mjs',join(dir,'scene.mjs')],['/rounded.js',join(dir,'node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js')],
 ['/three/three.module.js',join(dir,'node_modules/three/build/three.module.js')],
 ['/three/three.core.js',join(dir,'node_modules/three/build/three.core.js')],
]);
const server=createServer((req,res)=>{
 const raw=req.url;res.setHeader('Cache-Control','no-store');
 if(req.method!=='GET'){res.writeHead(405).end();return}
 if(raw==='/'){res.writeHead(200,{'Content-Type':'text/html; charset=UTF-8'}).end(html);return}
 const local=allow.get(raw);if(!local){res.writeHead(404).end();return}
 res.writeHead(200,{'Content-Type':'text/javascript; charset=UTF-8'});const f=createReadStream(local);f.on('error',()=>res.destroy());f.pipe(res);
});
await new Promise((yes,no)=>{server.once('error',no);server.listen(0,'127.0.0.1',yes)});
const port=server.address().port,profile=await mkdtemp(join(tmpdir(),'village-chrome-'));
const chromeBin=process.env.CHROME_BIN||'/usr/bin/google-chrome';
await access(chromeBin);
const chrome=spawn(chromeBin,['--headless=new','--no-sandbox','--no-first-run','--no-default-browser-check','--disable-background-networking',
 '--disable-component-update','--disable-sync','--disable-dev-shm-usage','--disable-domain-reliability',
 '--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader',
 '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--remote-debugging-address=127.0.0.1','--remote-debugging-port=0',
 '--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','pipe']});
let chromeLog='';chrome.stderr.on('data',b=>{chromeLog=(chromeLog+b.toString()).slice(-4000)});
let chromeError=null;chrome.on('error',e=>chromeError=e);
const chromeDone=once(chrome,'close').catch(()=>[]);
class DevTools{
 constructor(url){this.ws=new WebSocket(url);this.pending=new Map();this.next=0;this.exceptions=[];
  this.ready=new Promise((yes,no)=>{this.ws.addEventListener('open',yes,{once:true});this.ws.addEventListener('error',()=>no(Error('CDP socket failed')),{once:true})});
  this.ws.addEventListener('message',e=>{let msg;try{msg=JSON.parse(e.data)}catch{return}
   if(msg.id!==undefined){const p=this.pending.get(msg.id);if(!p)return;this.pending.delete(msg.id);clearTimeout(p.timer);msg.error?p.no(Error(msg.error.message)):p.yes(msg.result)}
   if(msg.method==='Runtime.exceptionThrown')this.exceptions.push(msg.params?.exceptionDetails?.exception?.description??msg.params?.exceptionDetails?.text??'browser exception');
  });
  this.ws.addEventListener('close',()=>{for(const p of this.pending.values()){clearTimeout(p.timer);p.no(Error('CDP socket closed'))}this.pending.clear()});
 }
 async send(method,params={}){
  await this.ready;const id=++this.next;
  return new Promise((yes,no)=>{const timer=setTimeout(()=>{this.pending.delete(id);no(Error('CDP timeout: '+method))},60000);
   this.pending.set(id,{yes,no,timer});this.ws.send(JSON.stringify({id,method,params}));});
 }
 async evaluate(expression){const result=await this.send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  if(result.exceptionDetails)throw Error(result.exceptionDetails.exception?.description??result.exceptionDetails.text);
  return result.result?.value;
 }
 close(){this.ws.close()}
}
let cdp=null,enc=null,encDone=null;
const begin=Date.now();
try{
 let devPort=null;
 for(let i=0;i<200;i++){
  if(chromeError||chrome.exitCode!==null)throw Error('Chrome startup failed: '+chromeLog);
  try{devPort=Number((await readFile(join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0]);if(devPort>0)break}catch{}
  await sleep(150);
 }
 if(!devPort)throw Error('DevTools startup timeout');
 const targets=await (await fetch('http://127.0.0.1:'+devPort+'/json/list')).json();
 const target=targets.find(x=>x.type==='page');if(!target?.webSocketDebuggerUrl)throw Error('no local page target');
 cdp=new DevTools(target.webSocketDebuggerUrl);await cdp.ready;
 await cdp.send('Runtime.enable');await cdp.send('Page.enable');
 await cdp.send('Page.navigate',{url:'http://127.0.0.1:'+port+'/'});
 let ready=false;
 for(let i=0;i<200;i++){if(await cdp.evaluate('typeof window.renderVillageFrame==="function"')){ready=true;break}if(cdp.exceptions.length)throw Error(cdp.exceptions[0]);await sleep(100)}
 if(!ready)throw Error('scene module initialization timed out: '+cdp.exceptions.join('; '));
 const scene=await cdp.evaluate('window.villageReceipt');if(scene.width!==1280||scene.height!==720||scene.fps!==24||scene.duration!==60||!scene.shadows||scene.threeRevision!=='170')throw Error('wrong render contract');
 console.log('NATIVE WEBGL',scene.webglVersion,scene.renderer,'Three',scene.threeRevision);
 const mp4=join(out,'chunk.mp4');
 enc=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','pipe:0',
  '-an','-c:v','libx264','-preset','fast','-threads','2','-crf','18','-pix_fmt','yuv420p','-r','24','-movflags','+faststart',mp4],{stdio:['pipe','ignore','inherit']});
 encDone=once(enc,'close');let pipeError=null;enc.stdin.on('error',e=>pipeError=e);enc.on('error',e=>pipeError=e);
 const digestSet=new Set(),firsts=[],seenShots=new Set();
 for(let i=start;i<end;i++){
  if(pipeError)throw pipeError;
  const frame=await cdp.evaluate('window.renderVillageFrame('+i+')');
  if(frame.frame!==i||typeof frame.name!=='string'||!frame.url?.startsWith('data:image/jpeg;base64,'))throw Error('bad actual frame '+i);
  const jpeg=Buffer.from(frame.url.slice(23),'base64');
  if(jpeg.length<5000||jpeg[0]!==255||jpeg[1]!==216||jpeg[jpeg.length-2]!==255||jpeg[jpeg.length-1]!==217)throw Error('invalid native JPEG '+i);
  digestSet.add(hash(jpeg));
  if(!seenShots.has(frame.name)){seenShots.add(frame.name);const file='shot-'+String(i).padStart(4,'0')+'.jpg';await writeFile(join(out,file),jpeg);firsts.push({frame:i,name:frame.name,file,sha256:hash(jpeg)})}
  if(!enc.stdin.write(jpeg))await once(enc.stdin,'drain');
  if((i-start)%48===0)console.log('RENDER FRAME',i,'seconds',Math.round((Date.now()-begin)/1000));
 }
 enc.stdin.end();const [status]=await encDone;enc=null;if(status!==0)throw Error('video encoder failed');
 if(digestSet.size<2)throw Error('actual render produced no changing frames');
 const bytes=await readFile(mp4);
 const receipt={schema:1,start,end,actualFrames:end-start,uniqueRenderedJpegs:digestSet.size,scene,firsts,outputSHA256:hash(bytes),outputBytes:bytes.length,
   sourceSHA256:hash(await readFile(join(dir,'scene.mjs'))),rendererSHA256:hash(await readFile(fileURLToPath(import.meta.url))),
   runtime:{node:process.version,chrome:execFileSync(chromeBin,['--version'],{encoding:'utf8'}).trim()},elapsedSec:(Date.now()-begin)/1000,
   voice:false,music:false,externalClip:false,publication:false};
 await writeFile(join(out,'receipt.json'),JSON.stringify(receipt,null,2)+'\n');console.log('CHUNK RECEIPT',JSON.stringify({start,end,frames:receipt.actualFrames,bytes:receipt.outputBytes,seconds:receipt.elapsedSec,sha:receipt.outputSHA256}));
}finally{
 if(enc){enc.stdin.destroy();enc.kill('SIGTERM');await encDone?.catch(()=>{})}
 if(cdp)cdp.close();chrome.kill('SIGTERM');await Promise.race([chromeDone,sleep(3000)]);
 await new Promise(yes=>server.close(yes));await rm(profile,{recursive:true,force:true});
}
