/* Optional, local-only practice result PNG. No account, storage, network or answer payload. */
(function(root){
 'use strict';
 const W=1080,H=1350,brand='www.justmockai.com';
 const modes=Object.freeze({strict:'Strict simulation',flexible:'Flexible practice',timed:'Timed practice'});
 const labels=new Set(['Score','Combined practice score','Session II merit practice score']);
 const finite=n=>typeof n==='number'&&Number.isFinite(n),count=n=>Number.isSafeInteger(n)&&n>=0&&n<=10000;
 function normalize(input){
  if(!input||input.completed!==true||typeof input.title!=='string'||!Object.hasOwn(modes,input.mode))return null;
  const title=input.title.replace(/\s+/g,' ').trim();if(!title||title.length>180||/[<>]|https?:\/\//i.test(title))return null;
  const {score,maximum,correct,wrong,unanswered,expectedQuestions}=input;
  if(!finite(score)||!finite(maximum)||maximum<=0||maximum>100000||score>maximum+1e-6||Math.abs(score)>100000||![correct,wrong,unanswered,expectedQuestions].every(count)||expectedQuestions<1||correct+wrong+unanswered!==expectedQuestions)return null;
  const attempted=correct+wrong,duration=finite(input.durationMs)&&input.durationMs>=0&&input.durationMs<=86400000?input.durationMs:null;
  return Object.freeze({title,mode:modes[input.mode],score,maximum,correct,wrong,unanswered,accuracy:attempted?(input.mode==='timed'?Math.round(correct*1000/attempted)/10:Math.round(correct*100/attempted)):null,duration,scoreLabel:labels.has(input.scoreLabel)?input.scoreLabel:'Score'});
 }
 const number=n=>new Intl.NumberFormat('en-IN',{maximumFractionDigits:2,useGrouping:false}).format(Object.is(n,-0)?0:n);
 function durationText(ms){if(ms===null)return 'Not recorded';const s=Math.floor(ms/1000),h=Math.floor(s/3600),m=Math.floor(s%3600/60);return (h?h+'h ':'')+m+'m '+s%60+'s'}
 const accuracyText=d=>d.accuracy===null?'No answers':(d.mode==='Timed practice'?d.accuracy.toFixed(1):String(d.accuracy))+'%';
 function summary(d){return d.title+' · '+d.mode+'. '+d.scoreLabel+': '+number(d.score)+' / '+number(d.maximum)+'. '+d.correct+' correct, '+d.wrong+' incorrect, '+d.unanswered+' unanswered. Accuracy '+(d.accuracy===null?'not available (no answers)':accuracyText(d))+'. Time '+durationText(d.duration)+'. Independent practice result. '+brand;}
 function font(ctx,size,weight=600){ctx.font=(weight>=650?'bold':'normal')+' '+size+'px "DejaVu Sans", Arial, sans-serif'}
 function text(ctx,value,x,y,size,color,weight=600,max=900,min=22){
  font(ctx,size,weight);while(ctx.measureText(value).width>max&&size>min)font(ctx,--size,weight);
  let shown=value;if(ctx.measureText(shown).width>max){while(shown.length>1&&ctx.measureText(shown+'…').width>max)shown=shown.slice(0,-1);shown+='…'}
  ctx.fillStyle=color;ctx.textBaseline='top';ctx.fillText(shown,x,y);
 }
 function lines(ctx,value,size,max){
  font(ctx,size,750);const result=[];let line='';
  for(const word of value.split(' ')){if(line&&ctx.measureText(line+' '+word).width>max){result.push(line);line=''}if(ctx.measureText(word).width>max){for(const ch of word){if(line&&ctx.measureText(line+ch).width>max){result.push(line);line=''}line+=ch}}else line+=(line?' ':'')+word}
  if(line)result.push(line);return result;
 }
 function rounded(ctx,x,y,w,h,r,color){ctx.beginPath();if(typeof ctx.roundRect==='function')ctx.roundRect(x,y,w,h,r);else{ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath()}ctx.fillStyle=color;ctx.fill()}
 function render(doc,d){
  const canvas=doc.createElement('canvas');canvas.width=W;canvas.height=H;const c=canvas.getContext('2d');if(!c)throw Error('Image rendering unavailable');
  const violet=c.createLinearGradient(0,0,W,H);violet.addColorStop(0,'#211435');violet.addColorStop(.62,'#372353');violet.addColorStop(1,'#161223');c.fillStyle=violet;c.fillRect(0,0,W,H);
  // Quiet vector pattern; no downloaded images, fonts or external resources.
  c.fillStyle='#594078';for(let x=840;x<=1030;x+=24)for(let y=28;y<=192;y+=24){c.globalAlpha=(x-820)/700;c.beginPath();c.arc(x,y,2.6,0,Math.PI*2);c.fill()}c.globalAlpha=1;
  rounded(c,68,65,82,82,20,'#f5edff');c.strokeStyle='#62409c';c.lineWidth=5;c.lineJoin='round';c.lineCap='round';c.beginPath();c.moveTo(84,88);c.quadraticCurveTo(100,82,109,94);c.quadraticCurveTo(120,82,136,88);c.lineTo(136,121);c.quadraticCurveTo(118,115,109,126);c.quadraticCurveTo(100,115,84,121);c.closePath();c.moveTo(109,94);c.lineTo(109,126);c.stroke();
  text(c,'JustMockAI',169,70,53,'#ffffff',750,590);text(c,'FREE MOCK TESTS',172,130,23,'#d8c6f4',700,550);
  rounded(c,70,192,940,944,42,'#fcfaff');
  text(c,'PRACTICE RESULT',116,233,25,'#6b42a5',750,840);
  let size=49,titleLines=lines(c,d.title,size,848);while(titleLines.length>3&&size>32)titleLines=lines(c,d.title,--size,848);
  if(titleLines.length>3)titleLines=[...titleLines.slice(0,2),titleLines[2]+'…'];
  titleLines.forEach((line,i)=>text(c,line,116,279+Math.max(0,(3-titleLines.length)*22)+i*(size+8),size,'#211535',750,848,30));
  const modeY=450;rounded(c,116,modeY,848,62,20,'#efe7fa');text(c,d.mode,136,modeY+16,29,'#5b368f',700,808);
  let scoreY=modeY+84;const scoreH=202;rounded(c,116,scoreY,848,scoreH,26,'#2d1d47');
  text(c,d.scoreLabel.toUpperCase(),146,scoreY+22,25,'#d8c6f4',700,790);
  text(c,number(d.score)+' / '+number(d.maximum),146,scoreY+65,96,'#ffffff',750,790,38);
  const cardsY=scoreY+222,gap=12,cell=(848-2*gap)/3;
  for(const [i,label,value,ink,bg] of [[0,'Correct',d.correct,'#206047','#e7f4ec'],[1,'Incorrect',d.wrong,'#903d53','#f8e9ee'],[2,'Unanswered',d.unanswered,'#574871','#eeeaf5']]){
   const x=116+i*(cell+gap);rounded(c,x,cardsY,cell,112,18,bg);text(c,String(value),x+17,cardsY+15,46,ink,750,cell-34);text(c,label,x+17,cardsY+70,24,ink,600,cell-34,19)
  }
  const factsY=cardsY+128,factCell=(848-gap)/2;
  for(const [i,label,value] of [[0,'Accuracy',accuracyText(d)],[1,'Time used',durationText(d.duration)]]){
   const x=116+i*(factCell+gap);rounded(c,x,factsY,factCell,111,18,'#f0ebf7');text(c,label,x+17,factsY+13,24,'#594575',650,factCell-34);text(c,value,x+17,factsY+49,37,'#2e1f46',750,factCell-34,23)
  }
  const footY=factsY+133;text(c,'Independent practice · Not an official exam result',116,footY,24,'#594575',600,848,20);
  text(c,brand,72,1192,48,'#fff',750,935);text(c,'Practise more. Keep improving.',76,1254,27,'#d8c6f4',600,930);
  return canvas;
 }
 function toPNG(canvas){return new Promise((resolve,reject)=>canvas.toBlob(blob=>blob&&blob.type==='image/png'?resolve(blob):reject(Error('PNG rendering unavailable')),'image/png'))}
 function mount(parent,input){
  const d=normalize(input);if(!parent||!d)return null;
  const doc=parent.ownerDocument,view=doc.defaultView||root,make=(tag,copy,cls)=>{const el=doc.createElement(tag);if(copy!==undefined)el.textContent=copy;if(cls)el.className=cls;return el};
  const card=make('section',undefined,'result-share-card');card.setAttribute('aria-label','Share practice result');const toggle=make('button','Share result','result-share-toggle');toggle.type='button';toggle.setAttribute('aria-expanded','false');
  const description=make('p','Create a result image to share or download. It contains only your score and test details.','result-share-note');
  const panel=make('div',undefined,'result-share-panel');panel.hidden=true;
  const state=make('p','','result-share-status');const preview=make('img',undefined,'result-share-preview');preview.alt=summary(d);preview.width=W;preview.height=H;preview.hidden=true;
  const actions=make('div',undefined,'result-share-actions'),share=make('button','Share PNG','result-share-native'),download=make('a','Download PNG','result-share-download');share.type='button';share.hidden=true;download.hidden=true;download.download='justmockai-practice-result.png';actions.append(share,download);panel.append(preview,actions,state);card.append(toggle,description,panel);parent.append(card);
  let url=null,file=null,pending=false,observer=null;
  function cleanup(){if(url){view.URL.revokeObjectURL(url);url=null}observer?.disconnect();observer=null}
  function nativeSupported(){try{return !!file&&typeof view.navigator.share==='function'&&typeof view.navigator.canShare==='function'&&view.navigator.canShare({files:[file]})}catch{return false}}
  async function prepare(){
   if(pending||url)return;pending=true;state.textContent='Creating your result image…';
   try{const blob=await toPNG(render(doc,d));if(!card.isConnected)return;url=view.URL.createObjectURL(blob);preview.src=url;preview.hidden=false;download.href=url;download.hidden=false;
    try{file=typeof view.File==='function'?new view.File([blob],download.download,{type:blob.type}):null}catch{file=null}
    share.hidden=!nativeSupported();state.textContent=share.hidden?'Image ready. Download it to share anywhere.':'Image ready. Choose Share PNG or Download PNG.';
   }catch{if(card.isConnected)state.textContent='Could not create the image. Close and open Share result to try again.'}finally{pending=false}
  }
  toggle.onclick=()=>{if(!card.isConnected)return;panel.hidden=!panel.hidden;toggle.setAttribute('aria-expanded',String(!panel.hidden));if(!panel.hidden){state.setAttribute('role','status');prepare()}else state.removeAttribute('role')};
  share.onclick=async()=>{if(!nativeSupported()){share.hidden=true;state.textContent='Direct sharing is unavailable. Download the PNG instead.';return}
   share.disabled=true;try{await view.navigator.share({files:[file],title:'JustMockAI practice result'});if(card.isConnected)state.textContent='Shared.'}
   catch(e){if(card.isConnected)state.textContent=e?.name==='AbortError'?'Share cancelled. You can still download the PNG.':'Could not share. Download the PNG instead.'}
   finally{share.disabled=false}};
  if(typeof view.MutationObserver==='function'){observer=new view.MutationObserver(()=>{if(!card.isConnected)cleanup()});observer.observe(doc.body,{childList:true,subtree:true})}
  return card;
 }
 // Editorial overrides use stable item IDs, never shuffled question positions.
 const targets=new Map([
  ['norcet-mains-new-year-2027-special-q001',{seconds:45,type:'Concept'}],
  ['norcet-mains-new-year-2027-special-q004',{seconds:120,type:'Numerical'}]
 ]);
 function paceRows(rows){
  const groups=new Map();
  const items=rows.map(({question:q,...row})=>{
   const text=String(q.stem||q.text||''),author=targets.get(row.scope?row.scope+'#'+q.id:q.id);
   const level=String(q.difficulty||'').toLowerCase();
   const difficulty=level==='easy'?'Easy':level==='medium'?'Medium':['hard','difficult'].includes(level)?'Difficult':'';
   const numerical=/\b(calculate|compute|simplify|evaluate|how many|how much|find the value)\b/i.test(text)||
    (/\d/.test(text)&&(/math|quant|arithmetic|numerical/i.test([q.subject,q.chapterId,q.section].join(" "))||[...Object.values(q.options||{})].filter(v=>/^\s*[₹$+−-]?\s*\d/.test(v)).length>=3));
   const words=text.trim().split(/\s+/).length;
   const type=author?.type||(numerical?'Numerical':words>=60?'Case study':'Concept');
   const weight=(difficulty==='Easy' ? 0.7:difficulty==='Difficult'?1.3:1)*(type==='Numerical'?1.4:type==='Case study'?1.2:1);
   const item={...row,type,difficulty,words,weight,authored:Boolean(author)};
   const group=row.group??0;
   if(!groups.has(group))groups.set(group,[]);
   groups.get(group).push(item);
   if(author)item.budgetMs=author.seconds*1000;
   return item;
  });
  // Allocate remaining time within each independently timed window.
  for(const group of groups.values()){
   const inferred=group.filter(r=>!r.authored);
   if(!inferred.length)continue;
   const available=group.reduce((n,r)=>n+(r.authored?r.baseMs-r.budgetMs:r.baseMs),0);
   const weight=inferred.reduce((n,r)=>n+r.weight,0);
   for(const r of inferred){
    if(!finite(r.baseMs)||r.baseMs<=0)continue;
    const estimate=r.untimed||available<=0?r.baseMs*r.weight:available*r.weight/weight;
    r.budgetMs=Math.max(1000,Math.round(estimate/1000)*1000);
   }
  }
  return items;
 }
 function paceLabel(r){return [r.difficulty,r.type].filter(Boolean).join(' · ')}
 // Nearest neighbours in this attempt only. Exclude the item itself and missing/skipped visits.
 function similarPace(row,rows){
  const distance=r=>Math.abs(r.weight-row.weight)+Math.abs(r.words-row.words)/100;
  const peers=rows.filter(r=>r!==row&&r.type===row.type&&r.difficulty===row.difficulty&&r.outcome==='correct'&&finite(r.durationMs)&&r.durationMs>0)
   .sort((a,b)=>distance(a)-distance(b)).slice(0,5);
  if(peers.length<3)return null;
  const times=peers.map(r=>r.durationMs).sort((a,b)=>a-b);
  return {count:times.length,median:(times[Math.floor((times.length-1)/2)]+times[Math.floor(times.length/2)])/2};
 }
 function mountPace(parent,row,rows=[]){
  if(!row||!finite(row.budgetMs))return;
  const box=parent.ownerDocument.createElement('div');
  box.className='pace-note';
  function line(tag,text){const n=parent.ownerDocument.createElement(tag);n.textContent=text;box.append(n)}
  line('strong',paceLabel(row)+' · '+(row.authored?'Practice target':'Estimated target')+' '+durationText(row.budgetMs));
  if(finite(row.durationMs)){
   const delta=Math.floor(row.durationMs/1000)*1000-row.budgetMs,slow=delta>=1000;
   box.dataset.pace=slow?'over':'within';
   line('span','Your time '+durationText(row.durationMs)+' · '+(Math.abs(delta)<1000?'On target':durationText(Math.abs(delta))+(slow?' over':' under')));
   const peer=similarPace(row,rows);
   if(peer)line('span','Your median for '+peer.count+' similar correct answers was '+durationText(peer.median)+'.');
   if(row.outcome==='unanswered')line('span','Try this one untimed before your next mock.');
   else if(slow)line('span',row.type==='Numerical'?'Write the formula and units first. Check the calculation on your second pass.':row.difficulty==='Easy'?'Practise recalling the key fact first. Flag it if you need a second read.':'Read the final question first, then look for the details you need.');
   else if(row.outcome==='incorrect')line('span','You have time to check the wording before committing to an answer.');
  }else line('span','No recorded visit');
  parent.append(box);
 }
 // Shared completed-test pace analysis. Excess time is an estimate, not a judgement of effort.
 function timeWasteSummary(rows,partial=false){
  const all=Array.isArray(rows)?rows:[],known=all.filter(r=>r&&count(r.number)&&r.number>0&&['correct','incorrect','unanswered'].includes(r.outcome)&&finite(r.budgetMs)&&r.budgetMs>0&&finite(r.durationMs)&&r.durationMs>=0);
  const flagged=known.filter(r=>r.durationMs-r.budgetMs>=1000).map(r=>({...r,excessMs:r.durationMs-r.budgetMs})).sort((a,b)=>b.excessMs-a.excessMs||a.number-b.number);
  return {flagged,known:known.length,unknown:all.length-known.length,partial:Boolean(partial),excessMs:flagged.reduce((n,r)=>n+r.excessMs,0)};
 }
 function mountTimeWaste(parent,rows,partial=false,openQuestion){
  if(!parent)return null;
  const d=timeWasteSummary(rows,partial),doc=parent.ownerDocument,make=(tag,text,cls)=>{const n=doc.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
  const card=make('section',undefined,'time-waste-card');card.setAttribute('aria-label','Question pace');card.append(make('h3','Question pace'));
  if(!d.known){card.append(make('p','Question timing was not recorded for this attempt.','muted'));parent.append(card);return card}
  const groups=make('div',undefined,'pace-breakdown');
  for(const type of ['Concept','Numerical','Case study']){
   const sample=rows.filter(r=>r.type===type&&finite(r.durationMs)&&r.durationMs>=0&&finite(r.budgetMs)&&r.outcome!=='unanswered');
   if(!sample.length)continue;
   const avg=key=>durationText(sample.reduce((n,r)=>n+r[key],0)/sample.length);
   const stat=make('div');
   stat.append(make('strong',type+' · '+sample.filter(r=>r.outcome==='correct').length+'/'+sample.length+' correct'),
    make('span',avg('durationMs')+' average · '+avg('budgetMs')+' target'));
   groups.append(stat);
  }
  if(groups.childElementCount)card.append(groups);
  card.append(make('p',d.flagged.length?d.flagged.length+' over target · '+durationText(d.excessMs)+' extra':'All recorded visits were within a second of target or faster.','time-waste-total'));
  card.append(make('p','Targets use the question type, available difficulty and test time, or a practice target set by an editor. Open an answer for individual feedback.','muted'));
  if(d.partial)card.append(make('p','Timing is partial. Earlier visits may not have been recorded.','muted'));
  if(d.flagged.length){
   const list=make('ol',undefined,'time-waste-list');
   for(const r of d.flagged){
    const item=make('li',undefined,'time-waste-row');
    const label='Question '+r.number+' · '+({correct:'Correct',incorrect:'Incorrect',unanswered:'Unanswered'}[r.outcome]);
    const title=make(openQuestion?'button':'strong',label);
    if(openQuestion){
     title.type='button';
     title.setAttribute('aria-label','Review '+label);
     title.onclick=()=>{
      const card=openQuestion(r.number-1);
      if(!card)return;
      if(card.tagName==='DETAILS')card.open=true;
      const target=card.querySelector(':scope > summary')||card;
      if(target===card)card.tabIndex=-1;
      target.focus({preventScroll:true});
      card.scrollIntoView({block:'start'});
     };
    }
    item.append(title,make('span',paceLabel(r)+' · Time: '+durationText(r.durationMs)+' · Target: '+durationText(r.budgetMs)),make('strong','+'+durationText(r.excessMs)+' extra','time-waste-extra'));
    list.append(item);
   }
   card.append(list);
  }
  parent.append(card);return card;
 }
 // The current visit stays in memory; only accumulated time persists. Cap at its section deadline.
 function createQuestionVisitTracker(){
  let visit=null;
  function checkpoint(timing,elapsed){
   if(!visit||!timing||!finite(elapsed))return;
   const end=Math.max(visit.since,Math.min(elapsed,visit.deadline)),delta=end-visit.since;
   if(delta>0)timing.questionMs[visit.id]=(timing.questionMs[visit.id]||0)+delta;
   visit.since=end;if(end>=visit.deadline)visit=null;
  }
  function enter(timing,id,elapsed,deadline){
   checkpoint(timing,elapsed);visit=null;
   if(!timing||typeof id!=='string'||!finite(elapsed)||!finite(deadline)||deadline<=elapsed)return;
   if(!Object.hasOwn(timing.questionMs,id))Object.defineProperty(timing.questionMs,id,{value:0,writable:true,enumerable:true,configurable:true});
   visit={id,since:elapsed,deadline};
  }
  function leave(timing,elapsed){checkpoint(timing,elapsed);visit=null}
  return {checkpoint,enter,leave,current:()=>visit?.id??null};
 }
 const api=Object.freeze({normalize,summary,render,mount,durationText,timeWasteSummary,paceRows,mountPace,mountTimeWaste,createQuestionVisitTracker});
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.JustMockAIResultShare=api;
})(typeof window==='undefined'?globalThis:window);
