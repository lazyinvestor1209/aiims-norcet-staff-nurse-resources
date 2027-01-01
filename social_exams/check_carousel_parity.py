"""Deterministic provider-free A/B golden parity of current carousel lane.

Both trees use the same interpreter, fonts and synthetic provider. The baseline
is the reviewed immutable current-main source, not a reimplementation or mock
of its rendering path. No external call, publishing, secret or state.
"""
import contextlib
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

def probe(root):
    os.environ["EXAMS_GEMINI_ENABLED"]="false"
    sys.path.insert(0,str(root/"social_exams"))
    import publish as p
    from ai import CHECKS
    requests=[]
    class Gemini:
        def call(self,model,prompt,records,schema):
            requests.append((model,prompt,json.loads(json.dumps(records)),schema))
            if "explanation" in schema["items"]["properties"]:
                return [{"index":r["index"],"stem":r["source_stem"],"explanation":r["source_explanation"]} for r in records]
            return [{"index":r["index"],"answer":r["source_answer"],**{k:True for k in CHECKS}} for r in records]
    original=p.prepare
    def offline_prepare(questions,key,enabled,renderer,require=False):
        return original(questions,"synthetic-not-a-real-key",True,renderer,require,client_factory=lambda _:Gemini())
    rows=[]
    def record(identity, result):
        questions,images,caption,mode=result
        return {"case":identity,"question":[(q.id,q.stem,q.options,q.answer,q.explanation,q.revision_of) for q in questions],
                "frames":[(im.mode,im.size,hashlib.sha256(im.tobytes()).hexdigest()) for im in images],
                "caption":caption,"mode":mode,"requests":list(requests)}
    with contextlib.redirect_stdout(io.StringIO()), patch.object(p,"prepare",offline_prepare), patch("urllib.request.urlopen",side_effect=AssertionError("Network forbidden")), patch("socket.create_connection",side_effect=AssertionError("Network forbidden")):
        for hour,day in ((6,"2026-12-30"),(14,"2026-12-31"),(10,"2027-01-01"),(10,"2027-01-02"),(10,"2027-01-03"),(10,"2027-01-04"),(10,"2027-01-05")):
            requests.clear()
            day=dt.date.fromisoformat(day)
            assert p.slots_for(day)[hour]=="carousel"
            rows.append(record((hour,str(day)),p.build(hour,day,[],history={},preview=True)))
        for cmd in ("mcq","concept","visual"):
            requests.clear()
            rows.append(record(cmd,p.build_manual(SimpleNamespace(command=cmd,key="legacy-parity-"+cmd),set(),set())))
    return rows

if __name__=="__main__":
    script=Path(__file__).resolve()
    if len(sys.argv)==3 and sys.argv[1]=="--probe":
        print(json.dumps(probe(Path(sys.argv[2]).resolve()),ensure_ascii=False,sort_keys=True))
    elif len(sys.argv)==2:
        def run(root):
            raw=subprocess.check_output([sys.executable,str(script),"--probe",str(root)],cwd=root,text=True)
            return json.loads(raw)
        expected=run(Path(sys.argv[1]).resolve())
        actual=run(script.parents[1])
        assert len(expected)==len(actual)==10
        for e,a in zip(expected,actual):
            for field in e:
                if e[field]!=a[field]:
                    raise AssertionError("Carousel parity mismatch: "+repr(e["case"])+" field: "+field)
        print("10 carousel golden cases: exact question/caption/provider-request and decoded RGB frame identity")
    else:
        raise SystemExit("Pass immutable baseline path")
