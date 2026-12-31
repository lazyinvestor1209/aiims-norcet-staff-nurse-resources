'use strict';
// Public runtime v2 is additive. The canonical schema-1 compatibility file
// remains byte-for-byte unchanged and the source index is never published.
const MAX_PUBLIC_SHARD_BYTES=256*1024, MAX_PRACTICE_SHARD_QUESTIONS=50;
const need=(ok,message)=>{if(!ok)throw Error(message)};
const json=value=>JSON.stringify(value)+'\n';
function composePublic(raw,{validate,profiles,catalogCounts,bytes,sha256,mockDifficulty=new Map()}){
 const data=validate(JSON.parse(raw)),counts=catalogCounts(data),files=new Map();
 const byId=new Map(data.questions.map(q=>[q.id,q]));
 const practice=data.questions.filter(q=>q.purpose===undefined||q.purpose==='practice');
 const groups=new Map(data.chapters.map(ch=>[ch.id,[]]));for(const q of practice)groups.get(q.chapterId).push(q);
 function shard(rows){
  need(rows.length>0&&rows.length<=MAX_PRACTICE_SHARD_QUESTIONS,'Invalid public SSC shard count');
  const content=json(rows),size=bytes(content),digest=sha256(content);
  need(size<=MAX_PUBLIC_SHARD_BYTES,'Public SSC shard exceeds byte limit');
  const name=digest+'.json';need(!files.has(name),'Duplicate public SSC shard identity');files.set(name,content);
  return {path:'./ssc-data/v2/'+name,sha256:digest,byteCount:size,count:rows.length};
 }
 function pack(rows){
  const refs=[];let pending=[];
  for(const q of rows){
   if(pending.length&&(pending.length>=MAX_PRACTICE_SHARD_QUESTIONS||bytes(json([...pending,q]))>MAX_PUBLIC_SHARD_BYTES)){refs.push(shard(pending));pending=[]}
   pending.push(q);
  }
  if(pending.length)refs.push(shard(pending));return refs;
 }
 const chapters=data.chapters.map(ch=>{const rows=groups.get(ch.id);return {...ch,practiceCount:rows.length,topics:ch.topics.map(t=>({...t,practiceCount:rows.filter(q=>q.topicId===t.id).length})),practiceIds:rows.map(q=>q.id),practiceShards:pack(rows)}});
 const mocks=data.mocks.map(m=>{need(!Object.hasOwn(m,'mockDifficulty'),'Canonical SSC source cannot supply an unverified whole-mock difficulty');const profile=profiles.find(p=>p.id===m.profileId);let offset=0;const sections=profile.subjects.map((subject,i)=>{const rows=m.questionIds.slice(offset,offset+profile.counts[i]).map(id=>byId.get(id));offset+=rows.length;return {subject,...shard(rows)}});return {...m,sections,...(mockDifficulty.has(m.id)?{mockDifficulty:mockDifficulty.get(m.id)}:{})}});
 const manifest={schema:2,exam:'ssc',catalogSha256:sha256(raw),questionCount:counts.total,practiceQuestionCount:counts.practice,mockQuestionCount:counts.mock,chapters,mocks};
 return {manifest:json(manifest),files};
}
function writePublic(root,bundle){
 const fs=require('node:fs'),path=require('node:path');
 const website=path.join(root,'website'),parent=path.join(website,'ssc-data'),dir=path.join(parent,'v2');
 function ensureDir(d){if(!fs.existsSync(d))fs.mkdirSync(d);const s=fs.lstatSync(d);need(s.isDirectory()&&!s.isSymbolicLink(),'Unsafe public SSC output directory')}
 const w=fs.lstatSync(website);need(w.isDirectory()&&!w.isSymbolicLink(),'Unsafe public SSC website root');ensureDir(parent);ensureDir(dir);
 const expected=new Map(bundle.files);expected.set('manifest.json',bundle.manifest);
 const validName=n=>n==='manifest.json'||/^[0-9a-f]{64}\.json$/.test(n);
 for(const n of fs.readdirSync(dir)){const s=fs.lstatSync(path.join(dir,n));need(validName(n)&&s.isFile()&&!s.isSymbolicLink(),'Unexpected public SSC output file');if(expected.has(n)&&n!=='manifest.json')need(fs.readFileSync(path.join(dir,n),'utf8')===expected.get(n),'Existing public SSC content-addressed shard mismatch')}
 const temp=fs.mkdtempSync(path.join(website,'.ssc-public-build-'));
 try{
  // All shard files are committed before changing the manifest pointer.
  for(const [name,content] of expected){const out=path.join(dir,name);if(fs.existsSync(out)&&fs.readFileSync(out,'utf8')===content)continue;const stage=path.join(temp,name);fs.writeFileSync(stage,content,'utf8');fs.renameSync(stage,out)}
  for(const n of fs.readdirSync(dir))if(!expected.has(n))fs.unlinkSync(path.join(dir,n));
 }finally{fs.rmSync(temp,{recursive:true,force:true})}
 return bundle;
}
module.exports={composePublic,writePublic,MAX_PUBLIC_SHARD_BYTES,MAX_PRACTICE_SHARD_QUESTIONS};
