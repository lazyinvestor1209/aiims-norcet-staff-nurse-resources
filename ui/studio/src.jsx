import React,{useState,useEffect,useLayoutEffect,useRef} from 'react';
import {createRoot} from 'react-dom/client';
import {flushSync} from 'react-dom';
import {motion,MotionConfig,useReducedMotion} from 'motion/react';
import {Home, BookOpen, ListChecks, ChartNoAxesCombined, Bookmark, History, Ellipsis, PanelLeftClose, PanelLeftOpen, Stethoscope, ArrowRight, Search, X, ChevronRight, Play} from 'lucide-react';

const pages=[['home-link','./','Home',Home],['library-link','./?library=1','Library',BookOpen],['progress-link','./?progress=1','My Progress',ListChecks],['metrics-link','./?metrics=1','Metrics',ChartNoAxesCombined]];
const extra=[['saved-link','./?saved=1','Saved',Bookmark],['resume','./?resume=1','Resume',History]];
const params=new URLSearchParams(location.search);
const legacyLibrary=!params.get('doc')&&!params.has('progress')&&!params.has('metrics')&&location.hash==='#library',legacySaved=!params.get('doc')&&params.get('progress')!=='1'&&params.get('metrics')!=='1'&&!params.has('library')&&!params.has('resume')&&location.hash==='#bookmarks';
const current=params.get('doc')?'Study':params.get('library')==='1'||legacyLibrary?'Library':params.get('progress')==='1'?'My progress':params.get('metrics')==='1'?'Metrics':params.get('saved')==='1'||legacySaved?'Saved questions':params.get('resume')==='1'?'Resume study':'Home';
function NavLink({item}){const [id,href,label,Icon]=item;return <a id={id} href={href} title={label}><Icon size={19} strokeWidth={1.8} aria-hidden="true"/><span>{label}</span></a>}
function QuickFind({close}){
 const [query,setQuery]=useState(''),[inventory,setInventory]=useState({chapters:[],directories:null}),reduce=useReducedMotion();
 useEffect(()=>{let active=true;if(typeof getMetrics==='function'&&typeof getCatalog==='function')Promise.all([getMetrics(),getCatalog()]).then(([data,catalog])=>{if(active)setInventory({chapters:data?.chapters||[],directories:catalog?.directories||null})});return()=>{active=false}},[]);
 const term=query.trim().toLowerCase(),routes=[...pages,...extra,['today','./#daily-study','Daily study',Play]];
 const matches=routes.filter(([, ,label])=>label.toLowerCase().includes(term));
 const chapters=term.length>=2?inventory.chapters.filter(c=>(c.name||c.id).toLowerCase().includes(term)||c.id.toLowerCase().replace(/-/g,' ').includes(term)).slice(0,6):[];
 const chapterSections=[['MCQs','MCQs/',ListChecks],['Concepts','Concepts/',BookOpen],['Mock tests','Mock-Tests/',ChartNoAxesCombined],['PYQs','Previous-Year-Questions/',History]];
 const direct=chapters.length===1&&inventory.directories?chapterSections.filter(([,folder])=>Object.hasOwn(inventory.directories,'Chapters/'+chapters[0].id+'/'+folder.slice(0,-1))):[];
 const chapterRoute=(id,folder)=>'./?doc='+encodeURIComponent('Chapters/'+id+'/'+folder);
 const findChapter='./?library=1&q='+encodeURIComponent(query.trim());
 return <motion.div className="studio-search-body" initial={reduce?false:{opacity:0,y:-7}} animate={{opacity:1,y:0}} transition={{duration:.18}}>
   <form className="studio-search-box" onSubmit={e=>{e.preventDefault();if(query.trim())location.href=findChapter}}><Search size={20} aria-hidden="true"/><input autoFocus value={query} onChange={e=>setQuery(e.target.value)} placeholder="Find chapters or navigate" aria-label="Find chapters or navigate"/><button type="button" onClick={close} aria-label="Close search"><X size={18}/></button></form>
   <div className="studio-search-results">{matches.map(([id,href,label,Icon])=><a key={id} href={href} onClick={close}><Icon size={18} aria-hidden="true"/><span>{label}</span><ChevronRight size={16} aria-hidden="true"/></a>)}{chapters.map(c=><a key={c.id} href={chapterRoute(c.id,'README.md')} onClick={close}><BookOpen size={18} aria-hidden="true"/><span>{c.name||c.id}</span><ChevronRight size={16} aria-hidden="true"/></a>)}{direct.map(([label,folder,Icon])=><a key={folder} href={chapterRoute(chapters[0].id,folder)} onClick={close}><Icon size={18} aria-hidden="true"/><span>{chapters[0].name||chapters[0].id} · {label}</span><ChevronRight size={16} aria-hidden="true"/></a>)}{query.trim()&&<a href={findChapter}><Search size={18} aria-hidden="true"/><span>Search chapters for “{query.trim()}”</span><ChevronRight size={16} aria-hidden="true"/></a>}</div>
 </motion.div>
}
function Shell(){
 const [collapsed,setCollapsed]=useState(()=>{try{return localStorage.getItem('nursing-studio-rail')==='1'}catch{return false}}),[open,setOpen]=useState(false);const dialog=useRef(null),trigger=useRef(null),opener=useRef(null);
 useLayoutEffect(()=>{document.body.classList.toggle('studio-rail-collapsed',collapsed)},[collapsed]);
 const toggleRail=()=>{const next=!collapsed;setCollapsed(next);try{localStorage.setItem('nursing-studio-rail',next?'1':'0')}catch{}};
 const show=()=>{opener.current=document.activeElement;flushSync(()=>setOpen(true))};
 const close=()=>{flushSync(()=>setOpen(false));if(dialog.current?.open)dialog.current.close();const previous=opener.current;if(previous?.isConnected&&previous!==document.body)previous.focus({preventScroll:true});else trigger.current?.focus({preventScroll:true})};
 useEffect(()=>{const key=e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(dialog.current?.open)close();else show()}};window.addEventListener('keydown',key);return()=>window.removeEventListener('keydown',key)},[]);
 useLayoutEffect(()=>{const d=dialog.current;if(open&&!d.open)d.showModal();else if(!open&&d.open)d.close()},[open]);
 return <MotionConfig reducedMotion="user">
  <div className="topbar-inner studio-topbar-inner">
   <a className="brand studio-brand" href="./"><span className="brand-mark"><Stethoscope size={23} aria-hidden="true"/></span><span>Nursing<span className="brand-accent"> Study</span><small>HUB</small></span></a>
   <button className="studio-rail-toggle" type="button" aria-label={collapsed?'Expand navigation':'Collapse navigation'} aria-pressed={collapsed} onClick={toggleRail}>{collapsed?<PanelLeftOpen size={20}/>:<PanelLeftClose size={20}/>}</button>
   <div className="studio-route-title">{current}</div>
   <button ref={trigger} className="studio-find" type="button" onClick={show} aria-label="Find study destination"><Search size={18} aria-hidden="true"/><span>Find anything</span><kbd>Ctrl K</kbd></button>
   <button id="theme" className="theme-button" type="button" aria-label="Switch color theme">◐ Theme</button>
   <nav className="studio-nav" aria-label="Main navigation">{pages.map(item=><NavLink key={item[0]} item={item}/>)}<details className="nav-more" id="nav-more"><summary title="More"><Ellipsis size={20} aria-hidden="true"/><span>More</span></summary><div className="nav-more-links">{extra.map(item=><NavLink key={item[0]} item={item}/>)}</div></details></nav>
  </div>
  <dialog ref={dialog} className="studio-search-dialog" onCancel={e=>{e.preventDefault();close()}} onClick={e=>{if(e.target===e.currentTarget)close()}} aria-label="Find study destination">{open&&<QuickFind close={close}/>}</dialog>
 </MotionConfig>
}
function Hero(){
 const [next,setNext]=useState(null);
 useEffect(()=>{const area=document.getElementById('daily-study');if(!area)return;const sync=()=>{const a=area.querySelector('[data-action-kind=continue]')||area.querySelector('[data-action-kind=quick]'),next=a?{href:a.getAttribute('href'),label:a.querySelector('strong')?.textContent}:null;setNext(previous=>previous?.href===next?.href&&previous?.label===next?.label?previous:next)};sync();const observer=new MutationObserver(sync);observer.observe(area,{childList:true,subtree:true});return()=>observer.disconnect()},[]);
 return <MotionConfig reducedMotion="user"><div className="hero-copy"><p className="eyebrow">NORCET · HPRCA · STAFF NURSE</p><p id="welcome-greeting" className="welcome-greeting">Welcome to your study space!</p><time id="welcome-date" className="welcome-date"></time><h1>Your study hub</h1><div className="hero-actions"><a className="cta" href={next?.href||'#daily-study'}>{next?.label||'Start today'} <ArrowRight size={17} aria-hidden="true"/></a><a className="hero-secondary" href="./?saved=1"><Bookmark size={16} aria-hidden="true"/> Saved questions</a></div></div>
 <motion.div className="studio-hero-side" initial={false} animate={{opacity:1,x:0}} transition={{duration:.35,ease:[.22,1,.36,1]}}><a className="hero-library" href="./?library=1"><span className="hero-library-icon"><BookOpen size={23} aria-hidden="true"/></span><span><strong>Explore chapters</strong><small>MCQs, mocks &amp; PYQs</small></span><ArrowRight size={18} aria-hidden="true"/></a><a className="studio-resume" href="./?resume=1"><History size={18} aria-hidden="true"/><span>Resume study</span><ChevronRight size={17} aria-hidden="true"/></a></motion.div></MotionConfig>
}
function mount(){
 const shell=document.querySelector('.topbar'),hero=document.querySelector('#home .hero');if(!shell||!hero)return;
 // Keep all original content nodes, routes and engine APIs. Mount before deferred app.js.
 const shellRoot=createRoot(shell),heroRoot=createRoot(hero);flushSync(()=>{shellRoot.render(<Shell/>);heroRoot.render(<Hero/>)});document.documentElement.classList.add('studio-react');
 const main=document.getElementById('main'),seen=new WeakSet(),selector='.practice-body > .learn-feedback,.practice-body > .result-hero';
 const refresh=records=>{for(const record of records)for(const node of record.addedNodes){if(node.nodeType!==1)continue;for(const el of [ ...(node.matches(selector)?[node]:[]), ...node.querySelectorAll(selector)]){if(seen.has(el))continue;seen.add(el);if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&el.animate)el.animate([{transform:'translateY(2px)'},{transform:'translateY(0)'}],{duration:140,easing:'cubic-bezier(.2,.8,.2,1)'})}}};
 new MutationObserver(refresh).observe(main,{childList:true,subtree:true});
}
mount();
