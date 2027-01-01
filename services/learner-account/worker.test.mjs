import test from 'node:test';
import assert from 'node:assert/strict';
import {handle,verifyIdentity} from './worker.mjs';
const host='https://www.justmockai.com',base=host+'/api/account/';
const req=(action,init={})=>new Request(base+action,init);
const env={AUTH_ENABLED:'true',AUTH_RELEASE_REVIEWED:'true',ACCOUNTS_DB:{},GOOGLE_CLIENT_ID:'test-client',GOOGLE_CLIENT_SECRET:'test-secret'};
const post={method:'POST',headers:{Origin:host}};
const pair=await crypto.subtle.generateKey({name:'RSASSA-PKCS1-v1_5',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'},true,['sign','verify']);
const jwk=await crypto.subtle.exportKey('jwk',pair.publicKey);Object.assign(jwk,{kid:'test-key',alg:'RS256',use:'sig'});
const keys=async url=>{assert.equal(url,'https://www.googleapis.com/oauth2/v3/certs');return Response.json({keys:[jwk]})};
const t=Math.floor(Date.now()/1000);
const claims={iss:'https://accounts.google.com',aud:'test-client',nonce:'nonce',sub:'google-subject',email:'synthetic@example.invalid',email_verified:true,iat:t,exp:t+600};
const b64=x=>Buffer.from(x).toString('base64url');
async function sign(c,h={alg:'RS256',kid:'test-key'}){const p=b64(JSON.stringify(h))+'.'+b64(JSON.stringify(c));return p+'.'+b64(await crypto.subtle.sign('RSASSA-PKCS1-v1_5',pair.privateKey,new TextEncoder().encode(p)))}
test('disabled auth is optional and no-store, even with no credentials',async()=>{
 const r=await handle(req('status'),{});assert.deepEqual(await r.json(),{available:false,user:null});assert.match(r.headers.get('cache-control'),/no-store/);
 assert.equal((await handle(req('start',post),{})).status,503);
 const unreviewed={...env,AUTH_RELEASE_REVIEWED:'false'};
 assert.deepEqual(await (await handle(req('status'),unreviewed)).json(),{available:false,user:null});
 assert.equal((await handle(req('start',post),unreviewed)).status,503);
 assert.equal((await handle(req('start',post),{...env,GOOGLE_CLIENT_ID:'REPLACE_WITH_WEB_CLIENT_ID'})).status,503);
});
test('origin and methods are enforced',async()=>{
 assert.equal((await handle(req('start',{method:'POST',headers:{Origin:'https://evil.invalid'}}),env)).status,403);
 assert.equal((await handle(req('delete',{method:'POST'}),env)).status,403);
 assert.equal((await handle(req('logout'),env)).status,405);
 assert.equal((await handle(new Request('https://preview.pages.dev/api/account/status'),env)).status,404);
});
test('start uses exact callback, limited scopes, state, nonce, PKCE and a secure cookie',async()=>{
 const r=await handle(req('start',post),env);assert.equal(r.status,303);
 const url=new URL(r.headers.get('Location'));assert.equal(url.origin,'https://accounts.google.com');assert.equal(url.searchParams.get('scope'),'openid email profile');
 assert.equal(url.searchParams.get('redirect_uri'),base+'callback');assert.equal(url.searchParams.get('code_challenge_method'),'S256');
 assert.match(url.searchParams.get('nonce'),/^[\w-]{43}$/);assert.match(url.searchParams.get('state'),/^[\w-]{43}$/);
 assert.match(r.headers.get('Set-Cookie'),/__Host-jm_oauth=.*; Path=\/; Secure; HttpOnly; SameSite=Lax; Max-Age=600/);
});
test('callback rejects missing state without exchanging code',async()=>{
 const r=await handle(req('callback?code=synthetic&state=wrong'),env,()=>{throw Error('Unexpected fetch')});
 assert.match(r.headers.get('Location'),/status=cancelled/);
});
test('cryptographically verifies Google identity; rejects incorrect claims and signatures',async()=>{
 const valid=await sign(claims);assert.deepEqual(await verifyIdentity(valid,'test-client','nonce',keys,t),{sub:claims.sub,email:claims.email,name:null});
 for(const change of [{aud:'other'},{iss:'https://evil.invalid'},{nonce:'wrong'},{exp:t-1},{iat:t+100},{email_verified:false},{azp:'other'}]){
  await assert.rejects(verifyIdentity(await sign({...claims,...change}),'test-client','nonce',keys,t));
 }
 await assert.rejects(verifyIdentity(await sign(claims,{alg:'none',kid:'test-key'}),'test-client','nonce',keys,t));
 const parts=valid.split('.');parts[1]=b64(JSON.stringify({...claims,email:'forged@example.invalid'}));await assert.rejects(verifyIdentity(parts.join('.'),'test-client','nonce',keys,t));
});
test('successful callback stores profile and hashed session only, with atomic D1 batch',async()=>{
 const start=await handle(req('start',post),env);const u=new URL(start.headers.get('Location'));
 const cookie=start.headers.get('Set-Cookie').split(';')[0];let statements;
 const db={prepare(sql){return {bind(...args){return {sql,args}}}},async batch(s){statements=s}};
 const fetcher=async (url,options)=>{
  if(url==='https://oauth2.googleapis.com/token'){
   assert.equal(options.body.get('code_verifier'),cookie.split('=')[1].split('.')[2]);
   return Response.json({id_token:await sign({...claims,nonce:u.searchParams.get('nonce')})});
  }return keys(url);
 };
 const r=await handle(req('callback?code=synthetic&state='+u.searchParams.get('state'),{headers:{Cookie:cookie}}),{...env,ACCOUNTS_DB:db},fetcher);
 assert.match(r.headers.get('Location'),/status=signed-in/);
 const raw=r.headers.getSetCookie().find(c=>c.startsWith('__Host-jm_session=')).split(';')[0].split('=')[1];
 assert.equal(statements.length,3);assert.equal(statements[0].args[1],claims.sub);assert.equal(statements[2].args[0],b64(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(raw))));
 assert.ok(!JSON.stringify(statements).includes(raw));assert.match(r.headers.get('cache-control'),/no-store/);
});
test('anonymous status never queries D1; old sessions cannot delete account',async()=>{
 const r=await handle(req('status'),env);assert.deepEqual(await r.json(),{available:true,user:null});
 const db={prepare(sql){assert.match(sql,/SELECT/);return {bind(){return {first:async()=>({id:'test',created_at:t-1000})}}}}};
 const stale=await handle(req('delete',{method:'POST',headers:{Origin:host,Cookie:'__Host-jm_session='+('a'.repeat(43))}}),{...env,ACCOUNTS_DB:db});
 assert.match(stale.headers.get('Location'),/status=reauthenticate/);
});
