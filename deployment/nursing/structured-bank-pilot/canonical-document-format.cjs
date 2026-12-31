'use strict';
// Shared deterministic source-presentation formatting, extracted unchanged from app.js.
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.JustMockNursingDocumentFormat=factory();})(typeof globalThis!=='undefined'?globalThis:this,function(){
function compactRawQuestionMetadata(md){
 let inQuestion=false,beforeOptions=false;
 return String(md).split('\n').map(line=>{
  if(/^#{2,6}\s+(?:Q(?:uestion)?\s*)?\d+[.):]\s+/i.test(line)){inQuestion=true;beforeOptions=true;return line}
  if(/^#{1,6}\s+/.test(line)){inQuestion=false;beforeOptions=false;return line}
  if(!inQuestion||!beforeOptions)return line;
  if(/^\s*(?:[-*]\s+)?(?:\*\*|__)?[A-D][.):](?:\*\*|__)?\s|^\s*<details\b/i.test(line)){beforeOptions=false;return line}
  // Only drop explicitly labelled internal fields in the front-of-question
  // metadata. Keep all difficulty, priority, exam evidence, and source clauses.
  const fields=line.split(/\s+(?:\||·)\s+/),hidden=/^\s*(?:[-*]\s+)?(?:\*\*|__)?(?:Question ID|Topic)(?:\*\*|__)?\s*:\s*(?:\*\*|__)?/i;
  if(!fields.some(value=>hidden.test(value)))return line;
  const kept=fields.flatMap(value=>hidden.test(value)?(value.match(/\[[^\]]+\]\([^)]+\)/g)||[]):[value]);
  return kept.join(' · ');
 }).join('\n');
}
function standaloneOptionLists(md){
 const lines=String(md).split('\n'),output=[];let fence=null;
 const choice=/^[ \t]{0,3}(?:\*\*|__)?([A-D])(?:\*\*|__)?[.)](?:\*\*|__)?[ \t]+\S/;
 for(let i=0;i<lines.length;i++){
  const line=lines[i],marker=line.match(/^ {0,3}(`{3,}|~{3,})/);
  if(marker){if(!fence)fence=marker[1];else if(marker[1][0]===fence[0]&&marker[1].length>=fence.length)fence=null;output.push(line);continue}
  if(!fence&&i+3<lines.length&&['A','B','C','D'].every((letter,j)=>lines[i+j].match(choice)?.[1]===letter)){
   if(output.length&&output.at(-1).trim())output.push('');
   for(let j=0;j<4;j++)output.push('- '+lines[i+j].trimStart());
   if(lines[i+4]?.trim())output.push('');
   i+=3;continue;
  }
  output.push(line);
 }
 return output.join('\n');
}
return {compactRawQuestionMetadata,standaloneOptionLists};
});
