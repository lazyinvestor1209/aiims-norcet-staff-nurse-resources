"""GitHub Git-data transport; injected authenticated request, never token storage."""
import base64,json
from social_pipeline.remote_slot_journal import Held,need,sha,encode
REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
class GitRefTransport:
    def __init__(self,request):self.request=request
    def api(self,method,path,data=None,allow404=False):
        code,body=self.request(method,"/repos/"+REPO+path,data)
        if code==404 and allow404:return None
        need(code in (200,201) and type(body) is dict,"GIT_REQUEST_FAILED")
        return body
    def read(self,ref):
        found=self.api("GET","/git/ref/"+ref,allow404=True)
        if found is None:return None
        tip=found["object"]["sha"];need(sha(tip,40) and found["ref"]=="refs/"+ref,"REF_READBACK")
        c=self.api("GET","/git/commits/"+tip);tree=self.api("GET","/git/trees/"+c["tree"]["sha"])
        rows=tree["tree"];need(tree.get("truncated") is False and len(rows)==1 and rows[0]["path"]=="journal.json" and rows[0]["type"]=="blob","JOURNAL_TREE")
        b=self.api("GET","/git/blobs/"+rows[0]["sha"]);need(b["encoding"]=="base64" and b["size"]<=262144,"JOURNAL_BLOB")
        raw=base64.b64decode(b["content"]);need(len(raw)==b["size"],"JOURNAL_LENGTH")
        return tip,json.loads(raw)
    def commit(self,parent,row):
        raw=encode(row);need(len(raw)<=262144,"JOURNAL_SIZE")
        b=self.api("POST","/git/blobs",{"content":base64.b64encode(raw).decode(),"encoding":"base64"})
        t=self.api("POST","/git/trees",{"tree":[{"path":"journal.json","mode":"100644","type":"blob","sha":b["sha"]}]})
        c=self.api("POST","/git/commits",{"message":"social slot journal","tree":t["sha"],"parents":[parent] if parent else []})
        need(sha(c["sha"],40),"COMMIT_SHA");return c["sha"]
    def create(self,ref,row):
        c=self.commit(None,row);self.api("POST","/git/refs",{"ref":"refs/"+ref,"sha":c});return c
    def append(self,ref,parent,row):
        current=self.read(ref);need(current is not None and current[0]==parent,"REF_LEASE")
        c=self.commit(parent,row)
        self.api("PATCH","/git/refs/"+ref,{"sha":c,"force":False});return c
