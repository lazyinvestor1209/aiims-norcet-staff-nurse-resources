(() => {
  const byId=id=>document.getElementById(id);
  const status=byId('account-status');
  const messages={cancelled:'Sign-in was cancelled or expired. You can try again.',unavailable:'Sign-in is temporarily unavailable. You can continue as a guest.','signed-in':'You are signed in.','signed-out':'You are signed out.',deleted:'Your account has been deleted.',reauthenticate:'Please sign in again before deleting your account.'};
  const key=new URL(location.href).searchParams.get('status');
  if(location.origin!=='https://www.justmockai.com'){
    status.textContent='Accounts are available on the main JustMockAI website when enabled.';
    const link=document.createElement('a');link.href='https://www.justmockai.com/account.html';link.textContent=' Open main website';status.append(link);return;
  }
  async function load(){
    try{
      const r=await fetch('/api/account/status',{cache:'no-store',credentials:'same-origin',headers:{Accept:'application/json'},signal:AbortSignal.timeout(5000)});
      if(!r.ok||!r.headers.get('Content-Type')?.includes('application/json'))throw Error();
      const data=await r.json();
      if(data.available!==true){status.textContent='Accounts are not available yet. You can continue as a guest.';return;}
      if(!data.user){
        byId('account-guest').hidden=false;
        status.textContent=key&&Object.hasOwn(messages,key)&&key!=='signed-in'?messages[key]:'Sign in to create or access your optional account.';return;
      }
      if(typeof data.user.email!=='string')throw Error();
      byId('account-name').textContent=data.user.name||'Your Google account';
      byId('account-email').textContent=data.user.email;
      byId('account-member').hidden=false;
      byId('account-delete').hidden=!data.user.canDelete;
      byId('account-reauth').hidden=!!data.user.canDelete;
      status.textContent=key==='reauthenticate'?messages[key]:'You are signed in.';
    }catch{status.textContent='Accounts are temporarily unavailable. You can continue as a guest.';}
  }
  load();
  // Avoid stale account data being shown after browser back/forward navigation.
  window.addEventListener('pageshow',e=>{if(e.persisted)location.reload();});
})();
