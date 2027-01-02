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
ADMISSION={"mode":"local_template","source_review_sha256":"d"*64,"template_sha256":"a"*64,"transcript_sha256":"b"*64}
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
            t,c=self.j.claim(self.s,"1"*32,st,t,script_admission=ADMISSION if st in ("script_reserve","script") else None);t,_=self.j.finish(self.s,t,c,A)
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
    def test_local_template_pinned_before_retry(self):
        t=self.effect("script_reserve")
        for bad in (None,{**ADMISSION,"mode":"provider"},{**ADMISSION,"source_review_sha256":"a"*64}):
            with self.assertRaisesRegex(Held,"LOCAL_SCRIPT_ADMISSION_REQUIRED"):self.j.claim(self.s,"1"*32,"script_reserve",t,script_admission=bad)
        t,c=self.j.claim(self.s,"1"*32,"script_reserve",t,script_admission=ADMISSION)
        t,_=self.j.resume_read(self.s,t,c,{"run":c["run"],"terminal":True,"effect":"none"})
        with self.assertRaisesRegex(Held,"LOCAL_SCRIPT_ADMISSION_DRIFT"):
            self.j.claim(self.s,"1"*32,"script_reserve",t,attempt=2,script_admission={**ADMISSION,"template_sha256":"f"*64})
        t,c=self.j.claim(self.s,"1"*32,"script_reserve",t,attempt=2,script_admission=ADMISSION)
        t,_=self.j.finish(self.s,t,c,A)
        with self.assertRaisesRegex(Held,"LOCAL_SCRIPT_ADMISSION_DRIFT"):
            self.j.claim(self.s,"1"*32,"script",t,script_admission={**ADMISSION,"transcript_sha256":"f"*64})
    def test_same_run_claim_race_distinct_real_git_commits(self):
        import tempfile,subprocess,threading,os
        from concurrent.futures import ThreadPoolExecutor
        with tempfile.TemporaryDirectory() as d:
            env=dict(os.environ,GIT_AUTHOR_NAME="Fixture",GIT_AUTHOR_EMAIL="fixture@example.invalid",GIT_COMMITTER_NAME="Fixture",GIT_COMMITTER_EMAIL="fixture@example.invalid",GIT_AUTHOR_DATE="2027-01-01T00:00:00Z",GIT_COMMITTER_DATE="2027-01-01T00:00:00Z")
            def cmd(*args,data=None,check=True):
                return subprocess.run(["git","-C",d,*args],input=data,capture_output=True,env=env,check=check)
            cmd("init","--bare")
            def commit(parent,row):
                blob=cmd("hash-object","-w","--stdin",data=encode(row)).stdout.strip()
                tree=cmd("mktree",data=b"100644 blob "+blob+b"\tjournal.json\n").stdout.decode().strip()
                return cmd("commit-tree",tree,*(["-p",parent] if parent else []),"-m","slot journal").stdout.decode().strip()
            class GitRace:
                def __init__(self):self.barrier=threading.Barrier(2);self.candidates=[]
                def read(self,ref):
                    r=cmd("rev-parse","--verify","refs/"+ref,check=False)
                    if r.returncode:return None
                    tip=r.stdout.decode().strip()
                    return tip,json.loads(cmd("show",tip+":journal.json").stdout)
                def create(self,ref,row):
                    tip=commit(None,row);cmd("update-ref","refs/"+ref,tip,"0"*40);return tip
                def append(self,ref,parent,row):
                    new=commit(parent,row);self.candidates.append(new);self.barrier.wait(timeout=5)
                    # Real Git conditional ref update, equivalent sibling
                    # fast-forward exclusion on an append-only nonforce ref.
                    cmd("update-ref","refs/"+ref,new,parent);return new
            git=GitRace();j=Journal(git);tip,_=j.start(self.s)
            def run():
                try:return j.claim(self.s,"1"*32,"research",tip)
                except Held:return None
            with ThreadPoolExecutor(max_workers=2) as pool:result=list(pool.map(lambda _:run(),range(2)))
            self.assertEqual(len(set(git.candidates)),2);self.assertEqual(sum(x is not None for x in result),1)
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
