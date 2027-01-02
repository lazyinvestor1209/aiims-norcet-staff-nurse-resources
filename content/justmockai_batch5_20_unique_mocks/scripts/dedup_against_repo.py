#!/usr/bin/env python3
"""Local 3-level duplicate scanner for JustMockAI Batch 5 JSON against cloned repos & PR branches."""
import argparse, json, re
from pathlib import Path

STOPWORDS = {
    "the","a","an","is","are","was","were","in","on","of","to","for","and","or","by",
    "with","at","from","as","which","what","who","whom","whose","when","where","how",
    "following","given","below","select","option","most","appropriate","correct",
}
def exact_key(t): return re.sub(r"\s+", " ", t.strip().lower())
def norm_key(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z\u0900-\u097f\s<>]", " ", re.sub(r"\d+", "<NUM>", t.lower()))).strip()
def toks(t):
    return {w for w in re.findall(r"[a-z\u0900-\u097f]+", t.lower()) if len(w) > 2 and w not in STOPWORDS}
def jacc(a, b): return (len(a & b) / len(a | b)) if (a and b) else 0.0

def extract(obj, src):
    out = []
    if isinstance(obj, list):
        for x in obj: out.extend(extract(x, src))
    elif isinstance(obj, dict):
        if isinstance(obj.get("text") or obj.get("question"), str) and ("options" in obj or "choices" in obj):
            out.append((str(obj.get("id") or obj.get("q_no") or src), obj.get("text") or obj.get("question"), str(src)))
        for v in obj.values():
            if isinstance(v, (list, dict)): out.extend(extract(v, src))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle-json", required=True)
    ap.add_argument("--repo", action="append", required=True)
    ap.add_argument("--threshold", type=float, default=0.72)
    ap.add_argument("--output", default="duplicate_audit_local.json")
    args = ap.parse_args()

    repo_qs = []
    for r in args.repo:
        p = Path(r)
        if not p.exists(): continue
        for fp in sorted(p.rglob("*.json")):
            if any(k in fp.parts for k in ("node_modules",".git","dist","build")): continue
            try: repo_qs.extend(extract(json.loads(fp.read_text(encoding="utf-8")), fp))
            except Exception: pass

    ex_m = {}; nm_m = {}; tl = []
    for qid, txt, src in repo_qs:
        ex_m.setdefault(exact_key(txt), (qid, src))
        nm_m.setdefault(norm_key(txt), (qid, src))
        tl.append((qid, src, toks(txt)))

    data = json.loads(Path(args.bundle_json).read_text(encoding="utf-8"))
    ex_d, nm_d, sm_f, checked = [], [], [], 0
    for mt in data.get("mock_tests", []):
        for sec in mt.get("sections", []):
            for q in sec.get("questions", []):
                checked += 1
                ek, nk, tk = exact_key(q["question"]), norm_key(q["question"]), toks(q["question"])
                cid = f"{mt['test_id']}:q{q['q_no']}"
                if ek in ex_m: ex_d.append({"candidate": cid, "matched": ex_m[ek]})
                elif nk in nm_m: nm_d.append({"candidate": cid, "matched": nm_m[nk]})
                elif len(tk) >= 4:
                    for mid, msrc, mt_tok in tl:
                        if len(mt_tok) >= 4 and jacc(tk, mt_tok) >= args.threshold:
                            sm_f.append({"candidate": cid, "matched": (mid, msrc), "jaccard": round(jacc(tk, mt_tok), 3)})
                            break
    rep = {"repoQuestionsIndexed": len(repo_qs), "checked": checked, "exact": ex_d, "normalized": nm_d, "semanticFlags": sm_f}
    Path(args.output).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Indexed {len(repo_qs)} repo Qs | Checked {checked} Qs | Exact={len(ex_d)} Norm={len(nm_d)} Sem={len(sm_f)}")

if __name__ == "__main__":
    main()
