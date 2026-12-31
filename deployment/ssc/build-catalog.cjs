'use strict';
// Canonical SSC banks are authored outside the public directory. Preserve the
// existing schema-1 compatibility export; a build never publishes source shards.
const MAX_BYTES=256*1024, MAX_QUESTIONS=50;
const need=(ok,message)=>{if(!ok)throw Error(message)};
const norm=s=>s.normalize('NFKC').trim().toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
const safePath=s=>typeof s==='string'&&/^(?:practice\/[a-z0-9-]+|mocks\/[a-z0-9-]+\/[a-z0-9-]+)\.json$/.test(s);
const localePath=s=>typeof s==='string'&&/^mocks\/[a-z0-9-]+\/locales\/hi\/[a-z0-9-]+\.json$/.test(s);
const localeAPI=require('../../website/ssc-catalog.js');
const exactKeys=(o,keys)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).sort().join('|')===[...keys].sort().join('|');
function compose({read,list,bytes,sha256,validate,catalogCounts}){
 const readJSON=p=>{const raw=read(p);need(typeof raw==='string'&&bytes(raw)<=MAX_BYTES,'SSC source size limit: '+p);return {raw,value:JSON.parse(raw)}};
 const index=readJSON('source-index.json').value;
 need(exactKeys(index,['schema','exam','chapters','questionBatches','mockManifests','expectedCounts',...(Object.hasOwn(index,'localizationBatches')?['localizationBatches']:[])])&&index.schema===1&&index.exam==='ssc','Invalid SSC source index');
 need(Array.isArray(index.chapters)&&Array.isArray(index.questionBatches)&&Array.isArray(index.mockManifests),'Missing SSC source arrays');
 const used=new Set(['source-index.json']);
 function source(ref){
  need(exactKeys(ref,['path','count','sha256'])&&safePath(ref.path)&&!used.has(ref.path)&&Number.isSafeInteger(ref.count)&&ref.count>0&&/^[0-9a-f]{64}$/.test(ref.sha256),'Invalid or repeated SSC source reference');
  used.add(ref.path);const f=readJSON(ref.path);need(sha256(f.raw)===ref.sha256,'SSC source digest mismatch: '+ref.path);return f.value;
 }
 const questions=[],sourceBatches=new Map();
 for(const ref of index.questionBatches){
  const batch=source(ref);
  need(Array.isArray(batch)&&batch.length===ref.count&&batch.length<=MAX_QUESTIONS,'Invalid SSC question batch: '+ref.path);
  for(const q of batch){
   const match=/^mocks\/([^/]+)\/([a-z0-9-]+)\.json$/.exec(ref.path);
   if(match){need(q.purpose==='mock'&&q.mockId===match[1]&&match[2]!=='manifest','Wrong SSC mock source ownership');const chapter=index.chapters.find(ch=>ch.id===q.chapterId);need(chapter&&chapter.subject===match[2],'Wrong SSC mock source subject')}
   else need(ref.path.startsWith('practice/')&&(q.purpose===undefined||q.purpose==='practice')&&q.mockId===undefined,'Wrong SSC practice source ownership');
   need(q.localization===undefined,'SSC source localization must come from a digest-bound sidecar');
   questions.push(q);
  }
  sourceBatches.set(ref.path,{ref,batch});
 }
 const mocks=index.mockManifests.map(ref=>{const m=source(ref);need(ref.count===1&&m&&ref.path==='mocks/'+m.id+'/manifest.json','Invalid SSC mock manifest source');return m});
 const locales=index.localizationBatches??[];
 need(Array.isArray(locales)&&(!Object.hasOwn(index,'localizationBatches')||locales.length>0),'Invalid SSC localization references');
 for(const ref of locales){
  need(exactKeys(ref,['path','count','sha256','sourcePath','sourceSha256'])&&localePath(ref.path)&&!used.has(ref.path)&&/^[0-9a-f]{64}$/.test(ref.sha256)&&/^[0-9a-f]{64}$/.test(ref.sourceSha256),'Invalid SSC locale reference');
  const expected=ref.path.replace('/locales/hi/','/'),source=sourceBatches.get(expected);
  need(ref.sourcePath===expected&&source&&source.ref.sha256===ref.sourceSha256&&ref.count===source.ref.count&&ref.count>0,'SSC locale source binding mismatch');
  const match=/^mocks\/([^/]+)\/locales\/hi\/([^/]+)\.json$/.exec(ref.path),mock=mocks.find(m=>m.id===match[1]);
  need(mock&&localeAPI.hindiSubject(mock.profileId,match[2])&&Array.isArray(mock.languages)&&JSON.stringify(mock.languages)===JSON.stringify(localeAPI.presentationLanguages),'SSC locale subject or language not authorized');
  const f=readJSON(ref.path),rows=f.value;need(sha256(f.raw)===ref.sha256&&Array.isArray(rows)&&rows.length===ref.count,'SSC locale digest/count mismatch');used.add(ref.path);
  for(let i=0;i<rows.length;i++){
   const h=rows[i],q=source.batch[i];
   need(exactKeys(h,['id','language','text','options','answer','optionRationales','rationale','reviewed',...(Object.hasOwn(h??{},'numericAlignment')?['numericAlignment']:[])])&&h.language==='hi'&&h.reviewed===true&&h.id===q.id&&h.answer===q.answer&&q.localization===undefined&&q.mockId===mock.id&&index.chapters.find(ch=>ch.id===q.chapterId)?.subject===match[2],'SSC locale identity/order/review/answer mismatch');
   // Preserve sign, order and repetition by default, including in every
   // answer option. Only an explicit reviewed, source-bound stem alignment
   // can explain legitimate Hindi word-order/repetition differences.
   const ordinal={पहली:'1',दूसरी:'2',तीसरी:'3',चौथी:'4',पाँचवीं:'5',छठी:'6',सातवीं:'7',आठवीं:'8',नौवीं:'9',दसवीं:'10'};
   const numeric=s=>{s=String(s).replace(/−/g,'-');return (s.match(/[+-]?\s*\d+(?:,\d{3})*(?:\.\d+)?/g)||[...(ordinal[s.trim()]?[ordinal[s.trim()]]:[])]).map(t=>t.replace(/[\s,]/g,''))};
   const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),from=numeric(q.text),to=numeric(h.text),sameValues=equal([...new Set(from)].sort(),[...new Set(to)].sort()),note=h.numericAlignment;
   const stemOK=equal(from,to)?note===undefined:Boolean(sameValues&&exactKeys(note,['sourceStem','translatedStem','reason'])&&equal(note.sourceStem,from)&&equal(note.translatedStem,to)&&typeof note.reason==='string'&&note.reason.trim().length>=12&&note.reason.length<=500);
   need(stemOK&&Array.isArray(h.options)&&h.options.length===4&&q.options.every((v,j)=>equal(numeric(v),numeric(h.options[j]))),'SSC locale numeric option/stem mismatch');
   need(Array.isArray(h.optionRationales)&&h.optionRationales.length===4&&h.rationale===h.optionRationales.map((r,j)=>'ABCD'[j]+'. '+(j===h.answer?'सही।':'गलत।')+' '+r).join('\n\n'),'SSC locale rationale alignment mismatch');
   q.localization={hi:{reviewed:true,sourceSignature:localeAPI.localizationSignature(q),text:h.text,options:h.options,answer:h.answer,optionRationales:h.optionRationales,rationale:h.rationale}};
   need(localeAPI.reviewedHindi(q),'Invalid SSC reviewed Hindi sidecar');
  }
 }
 const inventory=list();need(new Set(inventory).size===inventory.length&&inventory.length===used.size&&inventory.every(p=>used.has(p)),'Unlisted or missing SSC source file');
 const data={schema:1,exam:'ssc',questionCount:questions.length,chapters:index.chapters,questions,mocks,practiceQuestionCount:questions.filter(q=>q.purpose===undefined||q.purpose==='practice').length,mockQuestionCount:questions.filter(q=>q.purpose==='mock').length};
 validate(data);
 const ids=new Set,stems=new Set,objectives=new Set;
 for(const q of questions){need(typeof q.objective==='string'&&norm(q.objective)&&!objectives.has(norm(q.objective))&&norm(q.text)&&!stems.has(norm(q.text))&&!ids.has(q.id),'Duplicate SSC question or learning objective');ids.add(q.id);stems.add(norm(q.text));objectives.add(norm(q.objective))}
 const counts=catalogCounts(data),expected=index.expectedCounts;
 need(exactKeys(expected,['questionCount','practiceQuestionCount','mockQuestionCount','mockCount'])&&expected.questionCount===counts.total&&expected.practiceQuestionCount===counts.practice&&expected.mockQuestionCount===counts.mock&&expected.mockCount===counts.mocks,'SSC source count mismatch');
 return JSON.stringify(data,null,2)+'\n';
}
function build(root){
 const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),S=require('../../website/ssc-catalog.js'),{TextDecoder}=require('node:util');
 const base=path.join(root,'content','ssc'),output=path.join(root,'website','ssc-catalog.json'),decoder=new TextDecoder('utf-8',{fatal:true});
 need(fs.lstatSync(path.join(root,'content')).isDirectory()&&!fs.lstatSync(path.join(root,'content')).isSymbolicLink()&&fs.lstatSync(base).isDirectory()&&!fs.lstatSync(base).isSymbolicLink(),'Unsafe SSC source root');
 const inventory=[];function walk(dir,relative=''){for(const item of fs.readdirSync(dir,{withFileTypes:true})){const rel=relative?relative+'/'+item.name:item.name,full=path.join(dir,item.name);need(!item.isSymbolicLink(),'Unexpected SSC source symlink');if(item.isDirectory())walk(full,rel);else {need(item.isFile()&&(rel==='source-index.json'||(safePath(rel)||localePath(rel))),'Unexpected SSC source file: '+rel);inventory.push(rel)}}}walk(base);
 const raw=compose({read:p=>{need(inventory.includes(p),'Missing SSC source: '+p);return decoder.decode(fs.readFileSync(path.join(base,p)))},list:()=>inventory,bytes:s=>Buffer.byteLength(s,'utf8'),sha256:s=>crypto.createHash('sha256').update(s,'utf8').digest('hex'),validate:S.validate,catalogCounts:S.catalogCounts});
 // Generate public v2 artifacts even if the unchanged v1 already exists.
 const {composePublic,writePublic}=require('./build-public-catalog.cjs');
 const data=JSON.parse(raw),mockDifficulty=require('../mock-difficulty.cjs').sscReviewLevels(root,data,S.profiles);
 require('../holiday-special/release-proof.cjs').assertSpecialDifficulty(data,mockDifficulty);
 console.log('SSC WHOLE-MOCK DIFFICULTY:',mockDifficulty.size,'reviewed;',data.mocks.length-mockDifficulty.size,'pending');
 const bundle=composePublic(raw,{validate:S.validate,profiles:S.profiles,catalogCounts:S.catalogCounts,bytes:s=>Buffer.byteLength(s,'utf8'),sha256:s=>crypto.createHash('sha256').update(s,'utf8').digest('hex'),mockDifficulty});
 if(fs.existsSync(output)){need(!fs.lstatSync(output).isSymbolicLink()&&fs.lstatSync(output).isFile(),'Unsafe SSC output');if(fs.readFileSync(output,'utf8')===raw){writePublic(root,bundle);return raw;}}
 const temp=fs.mkdtempSync(path.join(path.dirname(output),'.ssc-build-'));try{const file=path.join(temp,'catalog.json');fs.writeFileSync(file,raw,'utf8');fs.renameSync(file,output)}finally{fs.rmSync(temp,{recursive:true,force:true})}
 writePublic(root,bundle);
 return raw;
}
if(require.main===module){const raw=build(require('node:path').resolve(__dirname,'../..'));console.log('SSC catalog generated:',Buffer.byteLength(raw),'bytes')}
module.exports={compose,build,MAX_BYTES,MAX_QUESTIONS};
