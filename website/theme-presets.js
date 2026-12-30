/* Theme preferences only; load synchronously in <head> before CSS.
   Keep the existing light/dark dataset for semantic colors and legacy pages.
   Do not defer the initial script. Mount a compact theme menu after DOM creation. */
(function(root,factory){
 'use strict';
 const api=factory(root);
 if(typeof module==='object'&&module.exports)module.exports=api;
 else root.SarkariPeThemes=api;
})(typeof window==='undefined'?globalThis:window,function(env){
 'use strict';
 const KEY='sarkaripe-theme-preset-v1',LEGACY='nursing-theme';
 const OPTIONS=Object.freeze([
  Object.freeze({id:'system',label:'System',scheme:'auto'}),
  Object.freeze({id:'sky',label:'Sky',scheme:'light'}),
  Object.freeze({id:'mint',label:'Mint',scheme:'light'}),
  Object.freeze({id:'sand',label:'Warm sand',scheme:'light'}),
  Object.freeze({id:'midnight',label:'Midnight',scheme:'dark'}),
  Object.freeze({id:'forest',label:'Forest dark',scheme:'dark'}),
  Object.freeze({id:'ember',label:'Ember Dark',scheme:'dark'})
 ]);
 const valid=value=>OPTIONS.some(o=>o.id===value);
 const migrate=value=>value==='dark'?'midnight':value==='light'?'sky':'system';
 function resolve(value,dark){
  const id=valid(value)?value:'system';
  return id==='system'?(dark?'midnight':'daylight'):id;
 }
 function scheme(id){return OPTIONS.find(o=>o.id===id)?.scheme||'light'}
 function getStored(key){try{return env.localStorage?.getItem(key)||null}catch{return null}}
 function putStored(key,value){try{env.localStorage?.setItem(key,value)}catch{}}
 const media=typeof env.matchMedia==='function'?env.matchMedia('(prefers-color-scheme: dark)'):null;
 const read=()=>{const value=getStored(KEY);return valid(value)?value:migrate(getStored(LEGACY))};
 let selected=read(),state=null,serial=0;
 const listeners=new Set();
 function apply(){
  const preset=resolve(selected,!!media?.matches),mode=scheme(preset),next={preference:selected,preset,scheme:mode};
  const html=env.document?.documentElement;
  if(html){
   const switching=!!html.dataset.themePreset&&(html.dataset.themePreset!==preset||html.dataset.theme!==mode);
   // Theme changes are atomic. Existing hover/card transitions must not briefly
   // interpolate two different palettes during a preference or media change.
   if(switching)html.dataset.themeSwitching='';
   try{
    html.dataset.themePreset=preset;html.dataset.theme=mode;html.style.colorScheme=mode;
    if(switching)void html.offsetWidth;
   }finally{if(switching)delete html.dataset.themeSwitching}
  }
  if(state&&Object.keys(next).every(k=>state[k]===next[k]))return state;
  state=Object.freeze(next);
  for(const cb of listeners)cb(state);
  return state
 }
 function get(){return state||apply()}
 function set(value){
  if(!valid(value))return get();
  selected=value;const next=apply();putStored(KEY,value);
  // Explicit choice mirrors the compatible scheme for older, unupgraded entry pages.
  // The versioned preference always takes precedence on upgraded pages.
  putStored(LEGACY,next.scheme);
  return next
 }
 function subscribe(cb){if(typeof cb!=='function')return ()=>{};listeners.add(cb);return ()=>listeners.delete(cb)}
 function mount(container){
  if(!container||!env.document)return ()=>{};
  const doc=env.document,wrap=doc.createElement('span'),trigger=doc.createElement('button'),menu=doc.createElement('span');
  const id='sarkaripe-theme-menu-'+(++serial),items=[];
  wrap.className='theme-preset-control';trigger.className='theme-preset-trigger';trigger.type='button';trigger.id=id+'-trigger';
  trigger.setAttribute('aria-label','Theme');trigger.setAttribute('aria-haspopup','menu');trigger.setAttribute('aria-expanded','false');trigger.setAttribute('aria-controls',id);
  const icon=doc.createElement('span');icon.className='theme-preset-icon';icon.setAttribute('aria-hidden','true');icon.textContent='◐';trigger.append(icon);
  menu.className='theme-preset-menu';menu.id=id;menu.setAttribute('role','menu');menu.setAttribute('aria-labelledby',trigger.id);menu.hidden=true;
  function syncSelection(current){
   trigger.title='Theme · '+OPTIONS.find(o=>o.id===current.preference).label;
   for(const item of items)item.setAttribute('aria-checked',String(item.dataset.themeOption===current.preference));
  }
  function close(restore=false){
   if(menu.hidden)return;
   menu.hidden=true;trigger.setAttribute('aria-expanded','false');if(restore)trigger.focus();
  }
  function focusItem(index){items[(index+items.length)%items.length].focus()}
  function open(index){
   menu.hidden=false;trigger.setAttribute('aria-expanded','true');
   focusItem(index??Math.max(0,items.findIndex(item=>item.getAttribute('aria-checked')==='true')));
  }
  for(const option of OPTIONS){
   const item=doc.createElement('button'),label=doc.createElement('span'),mark=doc.createElement('span');
   item.type='button';item.className='theme-preset-option';item.dataset.themeOption=option.id;item.tabIndex=-1;item.setAttribute('role','menuitemradio');item.setAttribute('aria-checked','false');
   label.textContent=option.label;mark.className='theme-preset-check';mark.setAttribute('aria-hidden','true');mark.textContent='✓';item.append(label,mark);
   item.addEventListener('click',()=>{set(option.id);close(true)});items.push(item);menu.append(item);
  }
  const toggle=()=>menu.hidden?open():close(true);
  const triggerKeys=e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();open(e.key==='ArrowDown'?0:items.length-1)}else if(e.key==='Escape'&&!menu.hidden){e.preventDefault();close(true)}};
  const menuKeys=e=>{
   const index=items.indexOf(doc.activeElement);
   if(e.key==='Escape'){e.preventDefault();close(true)}
   else if(e.key==='Tab'){close(true)}
   else if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();focusItem(index<0?0:index+(e.key==='ArrowDown'?1:-1))}
   else if(e.key==='Home'||e.key==='End'){e.preventDefault();focusItem(e.key==='Home'?0:items.length-1)}
   else if(e.key.length===1&&e.key!==' '&&!e.altKey&&!e.ctrlKey&&!e.metaKey){
    const first=e.key.toLowerCase();for(let i=1;i<=items.length;i++){const next=(Math.max(0,index)+i)%items.length;if(OPTIONS[next].label.toLowerCase().startsWith(first)){e.preventDefault();focusItem(next);break}}
   }
  };
  const dismissOutside=e=>{if(!wrap.contains(e.target))close(false)};
  const focusOutside=e=>{if(e.relatedTarget&&!wrap.contains(e.relatedTarget))close(false)};
  trigger.addEventListener('click',toggle);trigger.addEventListener('keydown',triggerKeys);menu.addEventListener('keydown',menuKeys);wrap.addEventListener('focusout',focusOutside);doc.addEventListener('pointerdown',dismissOutside,true);
  syncSelection(get());const unsubscribe=subscribe(syncSelection);
  wrap.append(trigger,menu);container.append(wrap);
  return ()=>{unsubscribe();doc.removeEventListener('pointerdown',dismissOutside,true);trigger.removeEventListener('click',toggle);trigger.removeEventListener('keydown',triggerKeys);menu.removeEventListener('keydown',menuKeys);wrap.removeEventListener('focusout',focusOutside);wrap.remove()}
 }
 function onSystemChange(){if(selected==='system')apply()}
 if(media?.addEventListener)media.addEventListener('change',onSystemChange);
 else if(media?.addListener)media.addListener(onSystemChange);
 env.addEventListener?.('storage',event=>{
  if(event.key===KEY||event.key===LEGACY||event.key===null){selected=read();apply()}
 });
 apply();
 return Object.freeze({options:OPTIONS,key:KEY,legacyKey:LEGACY,resolve,scheme,get,set,subscribe,mount,apply})
});
