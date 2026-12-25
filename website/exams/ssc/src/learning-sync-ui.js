import {rankedClient,rankedConfigured} from './ranked-client.js';
import {learningPayload,learningRpc,learningHistoryPage,learningPageSize} from './learning-sync.js';

export function mountLearningSync(root,history,{configured=rankedConfigured,connectClient=rankedClient,rpc=learningRpc}={}){
  if(!root)return ()=>{};
  let active=true,subscription=null,generation=0,client=null,account=null,pending=0,deleting=false;
  const make=(tag,value)=>{const e=document.createElement(tag);e.textContent=value;return e;};
  const button=(label,fn)=>{const b=make('button',label);b.type='button';b.onclick=fn;return b;};
  const notice=make('p','');notice.setAttribute('role','status');
  const body=document.createElement('div');
  root.append(make('h2','Account learning history'),make('p','Optional account backup of individual unranked attempts. Browser analytics remain separate. No automatic uploads.'),notice,body);
  const live=()=>active&&root.isConnected;
  const clear=()=>{generation++;account=null;body.replaceChildren();notice.textContent='Account changed. Review your account again.';};
  const current=async()=>{const {data,error}=await client.auth.getSession();if(error||!data?.session?.user?.id||!data.session.access_token)throw Error('Sign in through Ranked mock first.');return data.session;};
  const matches=async(expected,run)=>{if(!live()||generation!==run)return false;try{return (await current()).user.id===expected&&live()&&generation===run;}catch{return false;}};
  const eligible=history.map(entry=>({entry,payload:learningPayload(entry)})).filter(x=>x.payload);
  function render(session){
    body.replaceChildren();
    body.append(make('p','Signed-in account: '+(session.user.email||session.user.id)));
    body.append(make('p','Only upload attempts you personally completed. Older entries without a stable ID remain on this browser.'));
    const rows=document.createElement('div');
    for(const {entry,payload} of eligible){
      const row=document.createElement('p');
      const label=entry.examId.toUpperCase()+' · '+entry.mode+' · '+new Date(entry.date).toLocaleString()+' · '+entry.marks+'/'+entry.max;
      const upload=button('Upload this attempt',async()=>{
        if(!live()||!account||deleting)return;
        const expected=account,run=generation;
        if(!confirm('Upload this personal attempt to '+(session.user.email||expected)+'? Only continue if it is yours.'))return;
        upload.disabled=true;pending++;
        try{
          const fresh=await current();
          if(fresh.user.id!==expected||!live()||generation!==run)return;
          const saved=await rpc('govprep_save_learning_attempt',payload,fresh.access_token);
          if(saved!==true&&saved!==false)throw Error('Invalid backup response');
          if(await matches(expected,run))notice.textContent=saved===true?'Attempt backed up.':'Attempt already backed up.';
        }catch{if(await matches(expected,run))notice.textContent='Upload failed. Your local history is unchanged.';}
        finally{pending--;if(live()&&generation===run)upload.disabled=false;}
      });
      row.append(make('span',label+' '),upload);rows.append(row);
    }
    body.append(eligible.length?rows:make('p','No eligible new attempts on this browser yet.'));
    const remote=document.createElement('div');
    let cursor=null,seen=new Set(),busy=false;
    const more=button('Load older account attempts',()=>load(false));
    const hideMore=()=>{more.hidden=true;more.style.display='none';};
    const showMore=()=>{more.hidden=false;more.style.removeProperty('display');};
    hideMore();
    const resetPages=()=>{cursor=null;seen=new Set();remote.replaceChildren();hideMore();};
    const read=button('Load account history',()=>load(true));
    async function load(reset){
      if(!account||!live()||deleting||busy||(!reset&&!cursor))return;
      const expected=account,run=generation;
      busy=true;pending++;read.disabled=true;more.disabled=true;
      try{
        const fresh=await current();
        if(fresh.user.id!==expected||!live()||generation!==run)return;
        const list=await rpc('govprep_learning_history',{p_limit:learningPageSize,...(reset?{}:cursor)},fresh.access_token);
        if(!await matches(expected,run))return;
        const page=learningHistoryPage(list,reset?new Set():seen);
        if(reset){remote.replaceChildren();remote.append(make('h3','Account summaries'));}
        if(!page.rows.length&&reset)remote.append(make('p','No backed-up attempts yet.'));
        for(const row of page.rows){
          const item=make('p',row.exam_id.toUpperCase()+' · '+row.mode+' · '+new Date(row.completed_at).toLocaleString()+' · '+row.marks+'/'+row.max_marks+' · Client-reported ');
          const del=button('Delete this backup',()=>removeOne(row,del));
          item.append(del);remote.append(item);
        }
        seen=page.ids;cursor=page.cursor;if(cursor)showMore();else hideMore();
        notice.textContent='Loaded '+seen.size+' account attempt'+(seen.size===1?'':'s')+'.'+(cursor?' More may be available.':' End of history.');
      }catch{if(await matches(expected,run))notice.textContent='Could not load account history.';}
      finally{pending--;busy=false;if(live()&&generation===run){read.disabled=false;more.disabled=false;}}
    }
    async function removeOne(row,control){
      if(!account||!live()||deleting||!seen.has(row.attempt_id.toLowerCase()))return;
      if(pending){notice.textContent='Finish the pending backup or history request before deleting.';return;}
      const expected=account,run=generation;
      if(!confirm('Delete this backed-up '+row.mode+' attempt from '+(session.user.email||expected)+'? Local attempts and ranked results are not deleted.'))return;
      deleting=true;control.disabled=true;
      try{
        const fresh=await current();
        if(fresh.user.id!==expected||!live()||generation!==run)return;
        const removed=await rpc('govprep_delete_learning_attempt',{p_attempt_id:row.attempt_id},fresh.access_token);
        if(removed!==true&&removed!==false)throw Error('Invalid deletion response');
        if(!await matches(expected,run))return;
        // Reset the snapshot and cursor: the deleted row may have been the last cursor.
        resetPages();
        notice.textContent=removed?'Backup deleted. Local history is unchanged. Load account history to refresh.':'Backup is no longer present. Load account history to refresh.';
      }catch{if(await matches(expected,run))notice.textContent='Could not delete this backup. Retry after checking your account.';}
      finally{deleting=false;if(live()&&generation===run)control.disabled=false;}
    }
    const remove=button('Delete account learning history',async()=>{
      if(!account||!live()||deleting)return;
      if(pending){notice.textContent='Finish the pending backup or history request before deleting.';return;}
      const expected=account,run=generation;
      if(!confirm('Delete all backed-up learning summaries for '+(session.user.email||expected)+'? This cannot be undone. Local attempts and ranked results are not deleted.'))return;
      deleting=true;remove.disabled=true;
      try{
        const fresh=await current();
        if(fresh.user.id!==expected||!live()||generation!==run)return;
        const removed=await rpc('govprep_delete_learning_history',{},fresh.access_token);
        if(!Number.isInteger(removed)||removed<0||removed>1000)throw Error('Invalid deletion response');
        if(!await matches(expected,run))return;
        resetPages();
        notice.textContent='Deleted '+removed+' account learning summaries. Local history is unchanged.';
      }catch{if(await matches(expected,run))notice.textContent='Could not delete account learning history. Retry after checking your account.';}
      finally{deleting=false;if(live()&&generation===run)remove.disabled=false;}
    });
    body.append(read,remote,more,make('p','Account deletion here removes backed-up learning summaries only. Local copies can be uploaded again later.'),remove);
  }
  if(!configured){notice.textContent='Account backup is unavailable until Supabase is configured.';return ()=>{active=false;};}
  const open=button('Review signed-in account',async()=>{
    if(deleting)return;
    const run=++generation;account=null;body.replaceChildren();open.disabled=true;
    try{
      client??=await connectClient();
      if(!live()||generation!==run)return;
      if(!subscription){
        const result=client.auth.onAuthStateChange((event,session)=>{
          if(!active||event==='INITIAL_SESSION')return;
          if(account&&session?.user?.id!==account)clear();
        });
        subscription=result.data.subscription;
      }
      const session=await current();
      if(!live()||generation!==run)return;
      account=session.user.id;notice.textContent='Choose an attempt to upload or load existing account history.';render(session);
    }catch{if(live()&&generation===run)notice.textContent='Sign in through Ranked mock first, then review your account.';}
    finally{if(live())open.disabled=false;}
  });
  root.insertBefore(open,body);
  return ()=>{active=false;generation++;account=null;subscription?.unsubscribe();};
}
