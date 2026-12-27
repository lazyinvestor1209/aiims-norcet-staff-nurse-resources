/* Theme preferences only; load synchronously in <head> before CSS.
   Keep the existing light/dark dataset for semantic colors and legacy pages.
   Do not defer the initial script. Mount a selector after DOM creation. */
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
  Object.freeze({id:'forest',label:'Forest dark',scheme:'dark'})
 ]);
 const valid=value=>OPTIONS.some(o=>o.id===value);
 const migrate=value=>value==='dark'?'midnight':value==='light'?'mint':'system';
 function resolve(value,dark){
  const id=valid(value)?value:'system';
  return id==='system'?(dark?'midnight':'mint'):id;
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
  if(html){html.dataset.themePreset=preset;html.dataset.theme=mode;html.style.colorScheme=mode}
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
  const wrap=env.document.createElement('span'),label=env.document.createElement('label'),select=env.document.createElement('select');
  wrap.className='theme-preset-control';select.id='sarkaripe-theme-preset-'+(++serial);label.htmlFor=select.id;label.textContent='Theme';
  for(const option of OPTIONS){const o=env.document.createElement('option');o.value=option.id;o.textContent=option.label;select.append(o)}
  select.value=get().preference;
  const change=()=>set(select.value);select.addEventListener('change',change);
  const unsubscribe=subscribe(current=>{if(select.value!==current.preference)select.value=current.preference});
  wrap.append(label,select);container.append(wrap);
  return ()=>{unsubscribe();select.removeEventListener('change',change);wrap.remove()}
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
