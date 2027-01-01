// Optional account API; never participates in guest study or exam scoring.
const ORIGIN = 'https://www.justmockai.com';
const PREFIX = '/api/account';
const CALLBACK = ORIGIN + PREFIX + '/callback';
const LOGIN = '__Host-jm_oauth';
const SESSION = '__Host-jm_session';
const TTL = 7 * 86400;
const LOGIN_TTL = 600;
const enc = new TextEncoder();
const b64 = bytes => btoa(String.fromCharCode(...bytes)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const bytes = s => Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')), c=>c.charCodeAt(0));
const random = () => b64(crypto.getRandomValues(new Uint8Array(32)));
const digest = async s => b64(new Uint8Array(await crypto.subtle.digest('SHA-256',enc.encode(s))));
const now = () => Math.floor(Date.now()/1000);
const cookie = (name,value,age) => `${name}=${value}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=${age}`;
const getCookie = (request,name) => {
  const matches = (request.headers.get('Cookie')||'').split(';').map(s=>s.trim()).filter(s=>s.startsWith(name+'='));
  return matches.length===1 ? matches[0].slice(name.length+1) : '';
};
const headers = () => new Headers({'Cache-Control':'private, no-store, max-age=0','X-Robots-Tag':'noindex, nofollow','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Cross-Origin-Resource-Policy':'same-origin'});
function json(data,status=200,cookies=[]) {
  const h=headers();h.set('Content-Type','application/json; charset=utf-8');
  for(const c of cookies)h.append('Set-Cookie',c);
  return new Response(JSON.stringify(data),{status,headers:h});
}
function redirect(to,cookies=[]) {
  const h=headers();h.set('Location',to);for(const c of cookies)h.append('Set-Cookie',c);
  return new Response(null,{status:303,headers:h});
}
const account = (status,cookies=[]) => redirect(ORIGIN+'/account.html?status='+status,cookies);
const enabled = env => env.AUTH_ENABLED==='true' && env.AUTH_RELEASE_REVIEWED==='true' && !!env.ACCOUNTS_DB && typeof env.GOOGLE_CLIENT_ID==='string' && !!env.GOOGLE_CLIENT_ID && !env.GOOGLE_CLIENT_ID.startsWith('REPLACE_') && typeof env.GOOGLE_CLIENT_SECRET==='string' && !!env.GOOGLE_CLIENT_SECRET;
const tokenShape = s => typeof s==='string' && /^[A-Za-z0-9_-]{43}$/.test(s);
const sameOrigin = r => r.headers.get('Origin')===ORIGIN;
const validClaim = (s,max) => typeof s==='string' && s.length>0 && s.length<=max && !/[\x00-\x1f\x7f]/.test(s);
export async function verifyIdentity(token,client,nonce,fetcher=fetch,clock=now()) {
  if(typeof token!=='string'||token.length>16000)throw Error('Invalid identity');
  const parts=token.split('.');
  if(parts.length!==3||parts.some(s=>!s||!/^[A-Za-z0-9_-]+$/.test(s)))throw Error('Invalid identity');
  const decode = p => JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes(p)));
  const header=decode(parts[0]), claims=decode(parts[1]);
  if(header.alg!=='RS256'||!validClaim(header.kid,256))throw Error('Invalid identity');
  const result=await fetcher('https://www.googleapis.com/oauth2/v3/certs',{signal:AbortSignal.timeout(8000)});
  if(!result.ok)throw Error('Identity temporarily unavailable');
  const keys=(await result.json()).keys;
  const jwk=Array.isArray(keys)&&keys.find(k=>k.kid===header.kid&&k.kty==='RSA'&&(!k.alg||k.alg==='RS256')&&(!k.use||k.use==='sig'));
  if(!jwk)throw Error('Invalid identity');
  const key=await crypto.subtle.importKey('jwk',jwk,{name:'RSASSA-PKCS1-v1_5',hash:'SHA-256'},false,['verify']);
  if(!await crypto.subtle.verify('RSASSA-PKCS1-v1_5',key,bytes(parts[2]),enc.encode(parts[0]+'.'+parts[1])))throw Error('Invalid identity');
  if(!['https://accounts.google.com','accounts.google.com'].includes(claims.iss)||claims.aud!==client||
    (claims.azp!==undefined&&claims.azp!==client)||claims.nonce!==nonce||
    !Number.isSafeInteger(claims.exp)||claims.exp<=clock||!Number.isSafeInteger(claims.iat)||claims.iat>clock+60||claims.iat<clock-LOGIN_TTL-60||
    !validClaim(claims.sub,255)||claims.email_verified!==true||!validClaim(claims.email,320))throw Error('Invalid identity');
  return {sub:claims.sub,email:claims.email,name:validClaim(claims.name,160)?claims.name:null};
}
async function session(request,db) {
  const token=getCookie(request,SESSION);
  if(!tokenShape(token))return null;
  return db.prepare('SELECT u.id, u.email, u.name, s.created_at FROM learner_sessions s JOIN learner_users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>?').bind(await digest(token),now()).first();
}
async function start(env) {
  const state=random(),nonce=random(),verifier=random();
  const u=new URL('https://accounts.google.com/o/oauth2/v2/auth');
  u.search=new URLSearchParams({client_id:env.GOOGLE_CLIENT_ID,redirect_uri:CALLBACK,response_type:'code',scope:'openid email profile',state,nonce,code_challenge:await digest(verifier),code_challenge_method:'S256',prompt:'select_account'}).toString();
  return redirect(u.href,[cookie(LOGIN,[state,nonce,verifier,now()].join('.'),LOGIN_TTL)]);
}
async function callback(request,env,url,fetcher) {
  const clear=cookie(LOGIN,'',0);
  const [state,nonce,verifier,issued,...extra]=getCookie(request,LOGIN).split('.');
  const code=url.searchParams.get('code');
  if(extra.length||![state,nonce,verifier].every(tokenShape)||!/^\d{10}$/.test(issued||'')||now()-Number(issued)>LOGIN_TTL||Number(issued)>now()+60||
      url.searchParams.getAll('state').length!==1||url.searchParams.get('state')!==state||url.searchParams.getAll('code').length!==1||!validClaim(code,4096)||url.searchParams.has('error'))return account('cancelled',[clear]);
  try {
    const response=await fetcher('https://oauth2.googleapis.com/token',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({code,client_id:env.GOOGLE_CLIENT_ID,client_secret:env.GOOGLE_CLIENT_SECRET,redirect_uri:CALLBACK,grant_type:'authorization_code',code_verifier:verifier}),signal:AbortSignal.timeout(8000)});
    if(!response.ok)throw Error('Exchange failed');
    const identity=await verifyIdentity((await response.json()).id_token,env.GOOGLE_CLIENT_ID,nonce,fetcher);
    const db=env.ACCOUNTS_DB;const at=now();const fresh=random(),hashed=await digest(fresh);
    const old=getCookie(request,SESSION);
    const statements=[
      db.prepare('INSERT INTO learner_users (id,google_sub,email,name,created_at) VALUES (?,?,?,?,?) ON CONFLICT(google_sub) DO UPDATE SET email=excluded.email,name=excluded.name').bind(crypto.randomUUID(),identity.sub,identity.email,identity.name,at),
      db.prepare('DELETE FROM learner_sessions WHERE user_id=(SELECT id FROM learner_users WHERE google_sub=?) AND expires_at<=?').bind(identity.sub,at),
      db.prepare('INSERT INTO learner_sessions (token_hash,user_id,created_at,expires_at) SELECT ?,id,?,? FROM learner_users WHERE google_sub=?').bind(hashed,at,at+TTL,identity.sub)
    ];
    if(tokenShape(old))statements.splice(2,0,db.prepare('DELETE FROM learner_sessions WHERE token_hash=?').bind(await digest(old)));
    await db.batch(statements);
    return account('signed-in',[clear,cookie(SESSION,fresh,TTL)]);
  }catch{return account('unavailable',[clear]);} // No raw tokens, emails or errors in logs.
}
export async function handle(request,env,fetcher=fetch) {
  const url=new URL(request.url);
  if(url.origin!==ORIGIN||!url.pathname.startsWith(PREFIX+'/'))return json({error:'Not found'},404);
  const action=url.pathname.slice(PREFIX.length+1);
  if(!['status','start','callback','logout','delete'].includes(action))return json({error:'Not found'},404);
  const method=['status','callback'].includes(action)?'GET':'POST';
  if(request.method!==method)return json({error:'Method not allowed'},405);
  if(method==='POST'&&!sameOrigin(request))return json({error:'Forbidden'},403);
  if(!enabled(env))return action==='status'?json({available:false,user:null}):json({error:'Accounts temporarily unavailable'},503);
  try {
    if(action==='start')return start(env);
    if(action==='callback')return callback(request,env,url,fetcher);
    if(action==='status'){
      const s=await session(request,env.ACCOUNTS_DB);
      return json({available:true,user:s?{name:s.name,email:s.email,canDelete:now()-s.created_at<=900}:null});
    }
    const token=getCookie(request,SESSION),db=env.ACCOUNTS_DB;
    if(action==='logout'){
      if(tokenShape(token))await db.prepare('DELETE FROM learner_sessions WHERE token_hash=?').bind(await digest(token)).run();
      return account('signed-out',[cookie(SESSION,'',0),cookie(LOGIN,'',0)]);
    }
    const s=await session(request,db);
    if(!s)return account('signed-out',[cookie(SESSION,'',0)]);
    if(now()-s.created_at>900)return account('reauthenticate');
    // Foreign key cascade revokes every device's session.
    await db.prepare('DELETE FROM learner_users WHERE id=?').bind(s.id).run();
    return account('deleted',[cookie(SESSION,'',0),cookie(LOGIN,'',0)]);
  }catch{return json({error:'Accounts temporarily unavailable'},503);}
}
export default {fetch(request,env){return handle(request,env)}};
