import test from 'node:test';
import assert from 'node:assert/strict';
import { pilotConfig, createPilotClient } from './auth-pilot.mjs';

const url = 'https://abcdefghijklmnopqrst.supabase.co';
const key = 'sb_publishable_synthetic_test_only';
const ack = 'DISPOSABLE_TEST_PROJECT';
const config = pilotConfig(url, key, ack);
const credentials = {email:'synthetic@example.invalid',password:'not-a-real-password'};

test('configuration fails closed for wrong endpoint, secret or missing acknowledgement', () => {
  for (const value of [undefined,'http://abcdefghijklmnopqrst.supabase.co',url+'/auth/v1',
    url+'?x=1','https://abcdefghijklmnopqrst.supabase.co.evil.invalid','https://user@abcdefghijklmnopqrst.supabase.co']) {
    assert.throws(() => pilotConfig(value,key,ack));
  }
  for (const value of [undefined,'sb_secret_test','eyJlegacyToken','sb_publishable_bad key']) {
    assert.throws(() => pilotConfig(url,value,ack));
  }
  assert.throws(() => pilotConfig(url,key,''));
  assert.equal(config.url,url);
});

function mock({identity='synthetic-a',readError=false,loginError=false,logoutError=false,row=null}={}) {
  const calls=[];
  const client={
    auth:{
      signInWithPassword: async () => {calls.push('login');return loginError?
        {error:{message:'never display'}}:{data:{user:{id:'synthetic-a'},session:{access_token:'never expose'}}};},
      getUser:async()=>{calls.push('verify');return {data:{user:{id:identity}}};},
      signOut:async(options)=>{assert.deepEqual(options,{scope:'local'});calls.push('logout');return {error:logoutError?{}:null};}
    },
    from(table) {
      assert.equal(table,'govprep_learner_backups');
      calls.push('readMetadata');
      return {select(columns){assert.equal(columns,'format_version,updated_at');return {
        eq(column,value){assert.equal(column,'user_id');assert.equal(value,'synthetic-a');return {
          maybeSingle:async()=>({data:row,error:readError?{}:null})
        };}
      };}};
    }
  };
  const pilot=createPilotClient((u,k,opts)=>{
    assert.equal(u,url);assert.equal(k,key);
    assert.deepEqual(opts.auth,{persistSession:false,autoRefreshToken:false,detectSessionInUrl:false});
    return client;
  },config);
  return {pilot,calls};
}

test('read-only pilot signs in, verifies identity, inspects metadata and signs out',async()=>{
  const {pilot,calls}=mock({row:{format_version:1,updated_at:'2026-12-26T00:00:00Z'}});
  assert.deepEqual(await pilot.inspectOwnBackup(credentials),{authenticated:true,backupExists:true});
  assert.deepEqual(calls,['login','verify','readMetadata','logout']);
  await assert.rejects(pilot.inspectOwnBackup(credentials),/fresh pilot client/);
});
test('empty backup is a valid result and never creates a row',async()=>{
  const {pilot}=mock();
  assert.deepEqual(await pilot.inspectOwnBackup(credentials),{authenticated:true,backupExists:false});
});
test('wrong identity or metadata error fails closed and still signs out',async()=>{
  for(const options of [{identity:'other-user'},{readError:true}]){
    const {pilot,calls}=mock(options);
    await assert.rejects(pilot.inspectOwnBackup(credentials));
    assert.equal(calls.at(-1),'logout');
    if(options.identity) assert.ok(!calls.includes('readMetadata'));
  }
});
test('login failure does not attempt a read; logout failure is reported',async()=>{
  const a=mock({loginError:true});
  await assert.rejects(a.pilot.inspectOwnBackup(credentials),/sign-in failed/);
  assert.deepEqual(a.calls,['login']);
  const b=mock({logoutError:true});
  await assert.rejects(b.pilot.inspectOwnBackup(credentials),/sign-out could not be confirmed/);
});
