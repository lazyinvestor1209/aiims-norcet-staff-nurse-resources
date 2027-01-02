import unittest,copy,hashlib
from dataclasses import replace
from social_pipeline.remote_slot_journal import *
from social_pipeline.git_slot_transport import GitRefTransport
class FakeGit:
    def __init__(self):self.refs={};self.n=0;self.lose=False
    def next(self):self.n+=1;return ("%040x"%self.n)
    def read(self,r):return copy.deepcopy(self.refs.get(r))
    def create(self,r,d):
        if r in self.refs:raise Held("exists")
        t=self.next();self.refs[r]=(t,copy.deepcopy(d));return t
    def append(self,r,parent,d):
        if self.refs[r][0]!=parent:raise Held("nonfastforward")
        t=self.next();self.refs[r]=(t,copy.deepcopy(d))
        if self.lose:self.lose=False;raise TimeoutError("response lost")
        return t
A={"sha256":"d"*64,"size":123,"uri":"artifact:123:456:receipt.json"}
class Test(unittest.TestCase):
    def setUp(self):
        self.g=FakeGit();self.j=Journal(self.g);self.s=Slot("nursing","2027-01-03",19,"a"*64,"b"*64,"c"*64,"d"*40)
    def test_contract_drift_same_ref_and_stale_cas(self):
        tip,_=self.j.start(self.s)
        s2=replace(self.s,contract="e"*64);self.assertEqual(self.s.ref,s2.ref)
        with self.assertRaisesRegex(Held,"CONTRACT_DRIFT"):self.j.start(s2)
        t,c=self.j.claim(self.s,"1"*32,"research",tip)
        with self.assertRaises(Held):self.j.claim(self.s,"2"*32,"research",tip)
        self.j.finish(self.s,t,c,A)
        self.assertEqual(Journal(self.g).load(self.s)[1]["next"],1)
    def test_pure_resume_and_retry_cap(self):
        t,_=self.j.start(self.s)
        t,c=self.j.claim(self.s,"1"*32,"research",t)
        with self.assertRaises(Held):self.j.resume_read(self.s,t,c,{"run":c["run"],"terminal":False,"effect":"none"})
        t,_=self.j.resume_read(self.s,t,c,{"run":c["run"],"terminal":True,"effect":"none"})
        with self.assertRaises(Held):self.j.claim(self.s,"2"*32,"research",t)
        t,c=self.j.claim(self.s,"2"*32,"research",t,attempt=2);self.j.finish(self.s,t,c,A)
    def effect(self,stage):
        t,_=self.j.start(self.s)
        for st in STAGES:
            if st==stage:return t
            t,c=self.j.claim(self.s,"1"*32,st,t);t,_=self.j.finish(self.s,t,c,A)
    def test_voice_lost_ack_never_new_permit(self):
        t=self.effect("voice_generate");self.g.lose=True
        with self.assertRaisesRegex(Held,"UNCONFIRMED"):self.j.claim(self.s,"1"*32,"voice_generate",t)
        t,row=Journal(self.g).load(self.s);self.assertEqual(row["status"],"effect_reserved")
        with self.assertRaises(Held):self.j.claim(self.s,"2"*32,"voice_generate",t)
    def test_publish_uncertain_adopt_exact_once(self):
        t=self.effect("publish_send");t,c=self.j.claim(self.s,"1"*32,"publish_send",t)
        with self.assertRaises(Held):self.j.resume_read(self.s,t,c,{"run":c["run"],"terminal":True,"effect":"none"})
        with self.assertRaises(Held):self.j.reconcile(self.s,t,c,{"run":c["run"],"outcome":"absent"},A)
        t,row=self.j.reconcile(self.s,t,c,{"run":c["run"],"stage":"publish_send","outcome":"confirmed_success","receipt_sha256":A["sha256"]},A)
        self.assertEqual(STAGES[row["next"]],"verify_permalink")
        with self.assertRaises(Held):self.j.claim(self.s,"2"*32,"publish_send",t)
    def test_git_transport_nonforce_and_single_parent(self):
        seen=[]
        def request(method,path,data):
            seen.append((method,path,data))
            if path.endswith("/git/blobs"):return 201,{"sha":"a"*40}
            if path.endswith("/git/trees"):return 201,{"sha":"b"*40}
            if path.endswith("/git/commits"):return 201,{"sha":"c"*40}
            if method=="PATCH":return 200,{}
            raise AssertionError(path)
        git=GitRefTransport(request)
        git.read=lambda r:("d"*40,{})
        self.assertEqual(git.append(self.s.ref,"d"*40,{"x":1}),"c"*40)
        self.assertEqual(seen[-2][2]["parents"],["d"*40]);self.assertFalse(seen[-1][2]["force"])
if __name__=="__main__":unittest.main()
