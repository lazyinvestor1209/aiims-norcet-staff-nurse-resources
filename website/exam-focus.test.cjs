'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'exam-instructions.js'),'utf8');
function fixture(getUserMedia){
 const nodes=[],dl={},wl={};
 const element=(tag)=>{const el={tag,children:[],dataset:{},attrs:{},listeners:{},isConnected:true,hidden:false,textContent:'',append(...v){this.children.push(...v)},setAttribute(k,v){this.attrs[k]=v},getAttribute(k){return this.attrs[k]??null},focus(){this.focused=true;document.activeElement=this},showModal(){this.open=true},close(value){this.returnValue=value;this.open=false;this.listeners.close?.()},remove(){this.isConnected=false},classList:{add(c){el.className=((el.className||'')+' '+c).trim()}},addEventListener(k,fn){this.listeners[k]=fn}};nodes.push(el);return el};
 const document={body:element('body'),documentElement:element('html'),createElement:element,createElementNS:(_,tag)=>element(tag),addEventListener:(k,v)=>dl[k]=v,fullscreenEnabled:true,fullscreenElement:null,hidden:false,querySelector(selector){return selector==='dialog[open]'?nodes.find(n=>n.tag==='dialog'&&n.open):null},activeElement:null};
 document.documentElement.requestFullscreen=async()=>{document.fullscreenElement=document.documentElement;dl.fullscreenchange?.()};
 document.exitFullscreen=async()=>{document.fullscreenElement=null;dl.fullscreenchange?.()};
 const window={isSecureContext:true,addEventListener:(k,v)=>wl[k]=v};
 vm.runInNewContext(source,{window,document,navigator:{mediaDevices:{getUserMedia}},Promise});
 return {api:window.SarkariPeExamInstructions,document,dl,wl,nodes};
}
function find(el,cls){if(el.className===cls)return el;for(const child of el.children||[]){const match=find(child,cls);if(match)return match}return null}
test('focus starts on each active mock only, and exit focus restores layout',async()=>{
 const {api,document}=fixture(()=>{throw Error('no camera request expected')});assert.equal(document.body.dataset.mockFocus,undefined);
 api.beginSession();const controls=api.focusControls();assert.equal(document.body.dataset.mockFocus,'true');
 const focus=find(controls,'exam-focus-toggle');assert.equal(focus.textContent,'Exit Focus');focus.listeners.click();assert.equal(document.body.dataset.mockFocus,'false');
 // Re-rendering an existing session must preserve the learner's choice.
 api.beginSession();assert.equal(find(api.focusControls(),'exam-focus-toggle').textContent,'Enter Focus');
 api.endSession();assert.equal(document.body.dataset.mockFocus,undefined);api.beginSession();assert.equal(document.body.dataset.mockFocus,'true');api.endSession();
});
test('fullscreen is optional, starts only on click and exits at end',async()=>{
 const {api,document}=fixture();api.beginSession();const controls=api.focusControls();assert.equal(document.fullscreenElement,null);
 await find(controls,'exam-fullscreen-toggle').listeners.click();assert.equal(document.fullscreenElement,document.documentElement);api.endSession();assert.equal(document.fullscreenElement,null);
});
test('camera is opt-in, video-only, survives redraw, and all tracks stop on exit',async()=>{
 let calls=0,stopped=0,constraints;const stream={getTracks:()=>[{stop(){stopped++}},{stop(){stopped++}}]};
 const {api,document}=fixture(async value=>{calls++;constraints=value;return stream});api.beginSession();
 const guest=api.guest(true),camera=find(guest,'exam-camera-toggle'),video=find(guest,'exam-camera-preview');
 assert.equal(calls,0);assert.equal(video.hidden,true);assert.equal(find(guest,'exam-guest-avatar').children[0].tag,'svg');
 await camera.listeners.click();assert.equal(calls,1);assert.equal(constraints.audio,false);assert.equal(constraints.video,true);assert.equal(video.srcObject,stream);assert.equal(video.hidden,false);
 assert.equal(api.guest(true),guest);assert.equal(calls,1);
 api.endSession();assert.equal(stopped,2);assert.equal(video.srcObject,null);assert.equal(video.hidden,true);assert.equal(document.body.dataset.mockFocus,undefined);
});
test('late camera permission after leave is discarded; denial does not prevent test',async()=>{
 let grant,stopped=0;const {api}=fixture(()=>new Promise(resolve=>grant=resolve));api.beginSession();const guest=api.guest(true),camera=find(guest,'exam-camera-toggle'),pending=camera.listeners.click();api.endSession();grant({getTracks:()=>[{stop(){stopped++}}]});await pending;assert.equal(stopped,1);
 const denied=fixture(async()=>{throw Error('denied')});denied.api.beginSession();const b=denied.api.guest(true);await find(b,'exam-camera-toggle').listeners.click();assert.equal(find(b,'exam-camera-preview').hidden,true);assert.match(find(b,'exam-camera-status').textContent,/permission denied/);assert.equal(denied.document.body.dataset.mockFocus,'true');
});
test('pause, visibility change and pagehide shut off camera without touching timers',async()=>{
 let stopped=0;const {api,document,dl,wl}=fixture(async()=>({getTracks:()=>[{stop(){stopped++}}]}));api.beginSession();const guest=api.guest(true),camera=find(guest,'exam-camera-toggle');await camera.listeners.click();api.stopCamera();assert.equal(stopped,1);assert.equal(document.body.dataset.mockFocus,'true');
 await camera.listeners.click();document.hidden=true;dl.visibilitychange();assert.equal(stopped,2);document.hidden=false;await camera.listeners.click();wl.pagehide();assert.equal(stopped,3);assert.equal(document.body.dataset.mockFocus,undefined);
});

test('cached-page return retains usable focus controls but turns camera off',async()=>{
 let stopped=0;const {api,document,wl}=fixture(async()=>({getTracks:()=>[{stop(){stopped++}}]}));api.beginSession();const guest=api.guest(true),camera=find(guest,'exam-camera-toggle');await camera.listeners.click();const controls=api.focusControls();wl.pagehide({persisted:true});
 assert.equal(stopped,1);assert.equal(document.body.dataset.mockFocus,'true');assert.equal(find(guest,'exam-camera-preview').hidden,true);
 const focus=find(controls,'exam-focus-toggle');focus.listeners.click();assert.equal(document.body.dataset.mockFocus,'false');api.endSession();
});

test('exit focus during pending native fullscreen cancels the late result',async()=>{
 const {api,document}=fixture();let finish;
 document.documentElement.requestFullscreen=()=>new Promise(resolve=>{finish=()=>{document.fullscreenElement=document.documentElement;resolve()}});
 api.beginSession();const controls=api.focusControls(),pending=find(controls,'exam-fullscreen-toggle').listeners.click();find(controls,'exam-focus-toggle').listeners.click();finish();await pending;
 assert.equal(document.fullscreenElement,null);assert.equal(document.body.dataset.mockFocus,'false');api.endSession();
});

test('common card frame, grid and palette shell work for both families without mode logic',()=>{
 const {api,document}=fixture();
 for(const [title,headingTag,className] of [['NORCET mock','h3','card'],['SSC CGL mock','h2','ssc-mock-series-card']]){
  const {card,actions}=api.seriesCard({title,meta:'100 questions · 90 min',state:'Not started',headingTag,className});
  assert.match(card.className,/exam-series-card/);assert.equal(find(card,'exam-series-card-title').tag,headingTag);
  assert.equal(find(card,'exam-series-card-title').textContent,title);assert.match(actions.className,/exam-series-card-actions/);
  const grid=api.seriesGrid('base-grid');grid.append(card);assert.match(grid.className,/exam-series-grid/);
 }
 const shell=document.createElement('section'),header=document.createElement('header'),question=document.createElement('section'),palette=document.createElement('aside');
 api.decorateSimulator(shell,header,question,palette);assert.match(shell.className,/exam-simulator-shell/);assert.match(question.className,/exam-simulator-question/);assert.match(palette.className,/exam-simulator-palette/);assert.equal(palette.attrs['aria-label'],'Question navigation and submission');
 const disclosure=api.paletteDisclosure('Question navigation');assert.equal(disclosure.open,true);assert.equal(disclosure.children[0].tag,'summary');
});
test('Escape exits site focus without submission or timer mutation',()=>{
 const {api,document,dl}=fixture();api.beginSession();const controls=api.focusControls();let prevented=false;
 dl.keydown({key:'Escape',preventDefault(){prevented=true}});assert.equal(document.body.dataset.mockFocus,'false');assert.ok(prevented);assert.ok(find(controls,'exam-focus-toggle').focused);
 api.endSession();
});
test('camera denial retains the default avatar and practice-only privacy notice',async()=>{
 const {api}=fixture(async()=>{throw Error('denied')});api.beginSession();
 const guest=api.guest(true),avatar=find(guest,'exam-guest-avatar'),button=find(guest,'exam-camera-toggle');
 await button.listeners.click();assert.equal(avatar.children[0].tag,'svg');assert.match(find(guest,'exam-camera-note').textContent,/Practice only/);
 assert.match(find(guest,'exam-camera-note').textContent,/Nothing is recorded or uploaded/);api.endSession();
});

test('shared confirmation uses owned centered dialog, Cancel focus and no native browser confirm',async()=>{
 const {api,document,nodes}=fixture();
 const owner=document.createElement('section'),trigger=document.createElement('button');trigger.focus();
 const pending=api.confirmAction({owner,title:'Submit Test?',message:'This ends the test.',confirmLabel:'Submit Test'});
 const dialog=nodes.find(n=>n.tag==='dialog'&&n.open);
 assert.ok(dialog);assert.equal(dialog.attrs['aria-labelledby'],'exam-action-title');assert.equal(find(dialog,'exam-action-secondary').textContent,'Cancel');assert.equal(document.activeElement,find(dialog,'exam-action-secondary'));
 api.dismissAction(document.createElement('section'));assert.equal(dialog.open,true);
 find(dialog,'exam-action-secondary').listeners.click();assert.equal(await pending,false);assert.equal(document.activeElement,trigger);
 const confirmed=api.confirmAction({owner,title:'Submit Test?',message:'This ends the test.',confirmLabel:'Submit Test'});
 const yes=nodes.find(n=>n.tag==='dialog'&&n.open);find(yes,'exam-action-primary').listeners.click();assert.equal(await confirmed,true);
 const stale=api.confirmAction({owner,title:'Submit Test?',message:'This ends the test.'});api.dismissAction(owner);assert.equal(await stale,false);
});
test('score-neutral completion acknowledgment resolves and is not repeatable on cancel',async()=>{
 const {api,document,nodes}=fixture(),owner=document.createElement('section');
 const pending=api.completedAction({owner});
 const d=nodes.find(n=>n.tag==='dialog'&&n.open);
 assert.equal(find(d,'exam-action-title').textContent,'Test Completed');assert.equal(find(d,'exam-action-secondary'),null);assert.equal(find(d,'exam-action-primary').textContent,'OK');
 find(d,'exam-action-primary').listeners.click();assert.equal(await pending,true);
});

test('pagehide dismisses owned body-level completion or confirmation before BFCache restore',async()=>{
 const {api,document,nodes,wl}=fixture(),owner=document.createElement('section');
 for(const persisted of [true,false]){
  const pending=api.completedAction({owner});const d=nodes.find(n=>n.tag==='dialog'&&n.open);
  wl.pagehide({persisted});assert.equal(d.open,false);assert.equal(await pending,false);
  const confirm=api.confirmAction({owner,title:'Submit Test?',message:'Finish the test?'});
  wl.pagehide({persisted});assert.equal(await confirm,false);
  assert.equal(nodes.filter(n=>n.tag==='dialog'&&n.open).length,0);
 }
});

test('six independent mock difficulty levels use six accessible ascending bars; unknown remains pending',()=>{
 const {api}=fixture(),labels=['Very Easy','Easy','Moderate','Hard','Very Hard','Expert'];
 for(const [i,label] of labels.entries()){
  const level='L'+(i+1),meta={reviewed:true,level,confidence:'medium'},badge=api.mockDifficultyBadge(meta),svg=badge.children[0];
  assert.equal(api.mockDifficultyLevel(meta),level);assert.equal(badge.dataset.mockDifficulty,level);
  assert.equal(badge.children[1].textContent,level+' '+label);assert.equal(svg.attrs['aria-hidden'],'true');assert.equal(svg.attrs.focusable,'false');
  assert.equal(svg.children.length,6);assert.equal(svg.children.filter(r=>r.attrs.class.includes('mock-difficulty-filled')).length,i+1);
  assert.deepEqual(svg.children.map(r=>Number(r.attrs.height)),[3,5,7,9,11,13]);
  const frame=api.seriesCard({title:'Mock',mockDifficulty:meta});assert.equal(frame.card.dataset.mockDifficulty,level);
 }
 for(const invalid of [undefined,null,{level:'L3'}, {reviewed:true,level:'L7',confidence:'medium'},{reviewed:true,level:'L3',confidence:'low'},{reviewed:false,level:'L6',confidence:'high'},{reviewed:true,level:'L1',confidence:'medium',unexpected:true},{difficulty:'medium'}]){
  const badge=api.mockDifficultyBadge(invalid);assert.equal(badge.dataset.mockDifficulty,'pending');assert.equal(badge.children[1].textContent,'Difficulty review pending');
  assert.equal(badge.children[0].children.filter(r=>r.attrs.class.includes('mock-difficulty-filled')).length,0);
 }
 assert.equal(api.seriesCard({title:'Non-mock series'}).card.dataset.mockDifficulty,undefined);
 const rows=[{mockDifficulty:{reviewed:true,level:'L3',confidence:'high'}},{mockDifficulty:{reviewed:true,level:'L3',confidence:'medium'}},{}];
 let selected;const control=api.mockDifficultyFilter(rows,value=>selected=value),select=control.children[0].children[0],status=control.children[1];
 assert.equal(select.attrs['aria-label'],'Mock difficulty');assert.equal(select.children.length,8);assert.equal(status.textContent,'3 of 3 mock tests');
 select.value='L3';select.listeners.change();assert.equal(selected,'L3');assert.equal(status.textContent,'2 of 3 mock tests');
 select.value='pending';select.listeners.change();assert.equal(status.textContent,'1 of 3 mock tests');assert.equal(rows.filter(r=>api.mockDifficultyMatches(r,'pending')).length,1);
});

test('saved results never inherit current mock difficulty from a different source or exam profile',()=>{
 const {api}=fixture(),rating={reviewed:true,level:'L3',confidence:'medium'},record={signature:'6071eb07-160',mockDifficulty:rating};
 assert.equal(api.mockDifficultyForMasterResult(record,{signature:record.signature}),rating);
 assert.equal(api.mockDifficultyForMasterResult(record,{signature:record.signature},true),null);
 assert.equal(api.mockDifficultyForMasterResult(record,{signature:'00000000-160'}),null);
 assert.equal(api.mockDifficultyForMasterResult(record,{}),null);
 const profile={id:'cgl-fixture',questions:1,minutes:60,mins:[60],mark:2,penalty:.5},mock={id:'fixture',version:1,profileId:profile.id,questionIds:['q1'],mockDifficulty:rating};
 const q={id:'q1',text:'Fixture',answer:0,rationale:'Fixture explanation',difficulty:'easy',chapterId:'fixture',topicId:'fixture',options:['a','b','c','d'],source:{kind:'fixture'}},data={questions:[q]};
 const attempt={mockId:mock.id,mockVersion:1,profileId:profile.id,profileSnapshot:JSON.parse(JSON.stringify(profile)),questionOrder:[JSON.parse(JSON.stringify(q))]};
 const prior=JSON.stringify(attempt);assert.equal(api.mockDifficultyForSSCResult(data,mock,profile,attempt),rating);assert.equal(JSON.stringify(attempt),prior);
 for(const mutate of [a=>delete a.profileSnapshot,a=>a.profileSnapshot.minutes=59,a=>a.profileSnapshot.mins=[59],a=>a.profileSnapshot.penalty=.25,a=>a.profileId='another',a=>a.mockVersion=2,a=>a.questionOrder[0].options.reverse(),a=>a.questionOrder[0].rationale='altered']){
  const stale=JSON.parse(prior);mutate(stale);const before=JSON.stringify(stale);
  assert.equal(api.mockDifficultyForSSCResult(data,mock,profile,stale),null);assert.equal(JSON.stringify(stale),before);
 }
});

test('unwindowed exam uses real admitted rows, exposes filter feedback and restores cards',()=>{
 const {api,document,nodes}=fixture();
 const host=document.createElement('section');
 const insertions=[];
 const groups={available:[{record:{id:'one',mockDifficulty:{level:'L2',confidence:'high',reviewed:true}}},{record:{id:'held'}}]};
 api.examPageTemplate({host,groups,render(record,phase){
  assert.equal(phase,'available');
  host.children[0].before=(...items)=>insertions.push(...items);
  return record.id==='held'?null:api.seriesCard({title:'Full mock',mockDifficulty:record.mockDifficulty}).card;
 }});
 assert.equal(host.children.length,1);
 const [toolbar,empty]=insertions,section=host.children[0];
 const card=nodes.find(node=>node.tag==='article');
 assert.equal(card.attrs['aria-label'],'Full mock');
 assert.equal(card.children[0].children[0].tag,'h3');
 assert.equal(toolbar.children.length,1);
 assert.equal(find(toolbar,'mock-difficulty-count').textContent,'1 of 1 mock test');
 const select=nodes.find(node=>node.tag==='select');
 assert.equal(select.attrs['aria-label'],'Mock difficulty');
 for(const [level,hidden] of [['L6',true],['L2',false],['pending',true],['all',false]]){
  select.value=level;select.listeners.change();
  assert.equal(card.hidden,hidden);
  assert.equal(empty.hidden,!hidden);
  assert.equal(section.hidden,hidden);
  assert.equal(section.children[0].children[1].textContent,hidden?'0':'1');
 }
});

test('locked paper has a name, a difficulty and no launch target',()=>{
 const {api,nodes}=fixture();
 const card=api.manifestCard({family:'ssc',mock:{id:'future',questions:100,minutes:60,correctMarks:2},
  title:'Future paper',state:'Locked',href:null});
 assert.equal(card.dataset.sscMock,'future');
 assert.equal(card.dataset.mockDifficulty,'pending');
 assert.equal(nodes.find(node=>node.tag==='a'),undefined);
 assert.equal(nodes.find(node=>node.textContent==='Locked').tag,'span');
 assert.equal(nodes.find(node=>node.textContent==='Free').tag,'span');
});
