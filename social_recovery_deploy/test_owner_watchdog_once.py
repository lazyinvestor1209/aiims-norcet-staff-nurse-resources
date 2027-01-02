import base64,copy,datetime as dt,json,unittest
from unittest import mock
import importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location("owner_watchdog_once",Path(__file__).with_name("owner_watchdog_once.py"))
w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)

class Fake:
    def __init__(self,env,event):
        self.env=env;self.event=event;self.ref=None;self.head=env["GITHUB_SHA"];self.writes=[];self.calls=[];self.unknown=False
        self.tree="1"*40;self.commit="2"*40;self.raw=w.receipt_bytes(env,event);self.blob=w.blob_sha(self.raw)
        self.issue={"number":w.ISSUE,"id":w.ISSUE_ID,"locked":True,"state":"open","user":{"id":w.OWNER_ID,"login":w.OWNER}}
        self.comment={"id":event["comment_id"],"body":w.COMMAND,"created_at":event["comment_created_at"],"updated_at":event["comment_created_at"],"author_association":"OWNER","user":self.issue["user"],"issue_url":w.API+"/issues/"+str(w.ISSUE)}
    def call(self,m,p,b=None,**kw):
        self.calls.append((m,p))
        if m=="POST":self.writes.append(p)
        if p=="/git/ref/heads/main":return {"ref":"refs/heads/main","object":{"type":"commit","sha":self.head}}
        if p==w.claim_path():return self.ref
        if p=="/issues/"+str(w.ISSUE):return copy.deepcopy(self.issue)
        if p.startswith("/issues/comments/"):return copy.deepcopy(self.comment)
        if p=="/git/blobs":
            assert base64.b64decode(b["content"])==self.raw
            return {"sha":self.blob}
        if p=="/git/trees":return {"sha":self.tree}
        if p=="/git/commits":
            assert b["parents"]==[]
            return {"sha":self.commit}
        if p=="/git/refs":
            assert b=={"ref":w.CLAIM,"sha":self.commit}
            if self.ref is not None:raise w.Hold("already-claimed")
            self.ref={"ref":w.CLAIM,"object":{"type":"commit","sha":self.commit}}
            if self.unknown:raise w.Hold("uncertain")
            return self.ref
        if p=="/git/commits/"+self.commit:return {"sha":self.commit,"parents":[],"message":"Reserve ONE reviewed read-only watchdog diagnostic deployment; no replay","tree":{"sha":self.tree}}
        if p=="/git/trees/"+self.tree:return {"sha":self.tree,"truncated":False,"tree":[{"path":"receipt.json","mode":"100644","type":"blob","sha":self.blob,"size":len(self.raw)}]}
        if p=="/git/blobs/"+self.blob:return {"sha":self.blob,"encoding":"base64","size":len(self.raw),"content":base64.b64encode(self.raw).decode()}
        raise AssertionError(p)
class Tests(unittest.TestCase):
    def setUp(self):
        self.patch=mock.patch.object(w,"ISSUE",1234);self.patch.start();self.addCleanup(self.patch.stop)
        self.now=dt.datetime(2027,1,2,2,0,tzinfo=dt.timezone.utc)
        self.env={"GITHUB_REPOSITORY":w.REPO,"GITHUB_REPOSITORY_ID":str(w.REPO_ID),"GITHUB_REF":"refs/heads/main","GITHUB_ACTOR":w.OWNER,"GITHUB_ACTOR_ID":str(w.OWNER_ID),"GITHUB_TRIGGERING_ACTOR":w.OWNER,"GITHUB_RUN_ATTEMPT":"1","GITHUB_WORKFLOW_REF":w.REPO+"/"+w.WORKFLOW+"@refs/heads/main","GITHUB_SHA":"a"*40,"GITHUB_RUN_ID":"42","GITHUB_EVENT_NAME":"issue_comment"}
        owner={"id":w.OWNER_ID,"login":w.OWNER};created="2027-01-02T01:55:00Z"
        self.payload={"action":"created","repository":{"id":w.REPO_ID,"full_name":w.REPO,"default_branch":"main","owner":owner},"sender":owner,"issue":{"number":w.ISSUE,"id":w.ISSUE_ID,"locked":True,"state":"open","user":owner},"comment":{"id":10,"user":owner,"author_association":"OWNER","body":w.COMMAND,"created_at":created,"updated_at":created}}
        self.ev=w.gate(self.env,self.payload,self.now)
        self.api=Fake(self.env,self.ev)
    def test_actual_exact_trigger(self):
        self.assertEqual(self.ev,{"event":"issue_comment","comment_id":10,"comment_created_at":"2027-01-02T01:55:00Z"})
        self.assertEqual(w.gate({**self.env,"GITHUB_EVENT_NAME":"workflow_dispatch"},{},self.now)["event"],"workflow_dispatch")
    def test_invalid_context_and_events(self):
        for k in self.env:
            with self.assertRaises(w.Hold):w.gate({**self.env,k:"invalid"},self.payload,self.now)
        for obj,key,val in (("issue","locked",False),("issue","number",2),("issue","id",2),("issue","state","closed"),("issue","pull_request",{}),("comment","body","run"),("comment","updated_at","later"),("comment","author_association","MEMBER"),("repository","id",2),("sender","id",2)):
            p=copy.deepcopy(self.payload);p[obj][key]=val
            with self.assertRaises(w.Hold):w.gate(self.env,p,self.now)
        with self.assertRaises(w.Hold):w.gate(self.env,self.payload,self.now+dt.timedelta(minutes=16))
        with self.assertRaises(w.Hold):w.gate(self.env,self.payload,self.now-dt.timedelta(minutes=6))
    def test_exact_claim_once(self):
        self.assertEqual(w.reserve(self.api,self.env,self.ev),self.api.commit)
        self.assertEqual(self.api.writes,["/git/blobs","/git/trees","/git/commits","/git/refs"])
        n=len(self.api.writes)
        with self.assertRaises(w.Hold):w.reserve(self.api,self.env,self.ev)
        other={**self.env,"GITHUB_RUN_ID":"43","GITHUB_EVENT_NAME":"workflow_dispatch"}
        ev=w.gate(other,{},self.now)
        with self.assertRaises(w.Hold):w.reserve(self.api,other,ev)
        self.assertEqual(len(self.api.writes),n)
    def test_unknown_create_holds_and_blocks_next(self):
        self.api.unknown=True
        with self.assertRaises(w.Hold):w.reserve(self.api,self.env,self.ev)
        self.assertEqual(self.api.writes.count("/git/refs"),1)
        with self.assertRaises(w.Hold):w.reserve(self.api,self.env,self.ev)
        self.assertEqual(self.api.writes.count("/git/refs"),1)
    def test_live_comment_and_main_drift(self):
        for key,value in (("body","modified"),("updated_at","modified")):
            a=Fake(self.env,self.ev);a.comment[key]=value
            with self.assertRaises(w.Hold):w.reserve(a,self.env,self.ev)
            self.assertEqual(a.writes,[])
        a=Fake(self.env,self.ev);a.head="c"*40
        with self.assertRaises(w.Hold):w.reserve(a,self.env,self.ev)
        self.assertEqual(a.writes,[])
    def test_claim_receipt_ref_and_run_tampering(self):
        w.reserve(self.api,self.env,self.ev)
        for env in ({**self.env,"GITHUB_RUN_ID":"43"},{**self.env,"GITHUB_SHA":"b"*40}):
            with self.assertRaises(w.Hold):w.verify_claim(self.api,env,self.ev,self.api.commit)
        self.api.ref["object"]["sha"]="b"*40
        with self.assertRaises(w.Hold):w.verify_claim(self.api,self.env,self.ev,self.api.commit)
    def test_prewrite_recheck_and_no_cloudflare_call_after_drift(self):
        class Transport:
            def __init__(s,token):s.calls=[]
            def call(s,m,p,b):s.calls.append(m);return m
        class D:Cloudflare=Transport
        check=mock.Mock()
        api=w.guarded_cloudflare(D,"fixture-only",check)
        self.assertEqual(api.call("GET","fixed",None),"GET");check.assert_not_called()
        self.assertEqual(api.call("PATCH","fixed",{}),"PATCH");check.assert_called_once()
        check.side_effect=w.Hold("claim-changed")
        with self.assertRaises(w.Hold):api.call("POST","fixed",{})
        self.assertEqual(api.calls,["GET","PATCH"])
    def test_exact_audited_helper(self):
        self.assertEqual(w.load_audited().SOURCE,w.SOURCE)
    def test_accept_legacy_and_long_stateless_tokens_without_format_length_guess(self):
        legacy="fixtureToken"+"X"*29
        stateless="ghs_12345_"+("A"*200)+"."+("B"*1000)+"."+("C"*400)
        for token in (legacy,stateless):
            transport=mock.Mock()
            w.GitHub(token,opener=transport)
            transport.open.assert_not_called()
        for token in ("",None,"a b","a\nb","a\rb","a\x00b","न","a:b"):
            with self.assertRaises(w.Hold):w.GitHub(token,opener=mock.Mock())
        self.assertEqual(w.COMMAND,"deploy-reviewed-watchdog-diagnostic-2d35d1fe-authfix1-once")
        p=copy.deepcopy(self.payload);p["comment"]["body"]="deploy-reviewed-watchdog-diagnostic-2d35d1fe-once"
        with self.assertRaises(w.Hold):w.gate(self.env,p,self.now)
    def test_no_non_allowlisted_api(self):
        api=w.GitHub("fixture-token-for-no-network",opener=mock.Mock())
        for m,p,b in (("POST","/issues",{}),("DELETE",w.claim_path(),{}),("PATCH","/git/refs",{}),("GET","/repos/other",None)):
            with self.assertRaises(w.Hold):api.call(m,p,b)
        api.opener.open.assert_not_called()
    def test_strict_duplicate_json(self):
        with self.assertRaises(w.Hold):w.strict(b'{"x":1,"x":2}')
if __name__=="__main__":unittest.main()
