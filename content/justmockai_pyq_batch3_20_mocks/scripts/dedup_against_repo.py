#!/usr/bin/env python3
"""Local 3-level duplicate scanner for JustMockAI PYQ Batch 3 against cloned repos & PR branches.

Usage:
    python3 scripts/dedup_against_repo.py \
        --bundle-dir . \
        --repo /path/to/test-ai-platform \
        --repo /path/to/aiims-norcet-staff-nurse-resources \
        --output reports/local_repo_duplicate_audit.json
"""
import argparse, json, re
from pathlib import Path

STOPWORDS = {
    "the","a","an","is","are","was","were","in","on","of","to","for","and","or","by",
    "with","at","from","as","which","what","who","whom","whose","when","where","how",
    "following","given","below","select","option","most","appropriate","correct",
    "statement","that","this","be","it","its","will","would","can","into","about",
    "there","then","than","not","no","all","some","any","each","two","one","three",
    "four","number","value","find","called","known","used","related","same","way",
}

def exact_key(text): return re.sub(r"\s+", " ", text.strip().lower())
def normalized_key(text):
    s = re.sub(r"\d+", "<NUM>", text.lower())
    s = re.sub(r"[^a-z\u0900-\u097f\s<>]", " ", s)
    return re.sub(r"\s+", " ", s).strip()
def content_tokens(text):
    return {w for w in re.findall(r"[a-z\u0900-\u097f]+", text.lower()) if len(w) > 2 and w not in STOPWORDS}
def jaccard(a, b): return (len(a & b) / len(a | b)) if (a and b) else 0.0

def extract_questions(obj, src):
    out = []
    if isinstance(obj, list):
        for el in obj: out.extend(extract_questions(el, src))
    elif isinstance(obj, dict):
        if isinstance(obj.get("text") or obj.get("question"), str) and ("options" in obj or "choices" in obj):
            out.append((str(obj.get("id") or src), obj.get("text") or obj.get("question"), str(src)))
        for v in obj.values():
            if isinstance(v, (list, dict)): out.extend(extract_questions(v, src))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle-dir", default=".")
    ap.add_argument("--repo", action="append", required=True)
    ap.add_argument("--threshold", type=float, default=0.72)
    ap.add_argument("--output", default="reports/local_repo_duplicate_audit.json")
    args = ap.parse_args()

    repo_qs = []
    for rdir in args.repo:
        p = Path(rdir)
        if not p.exists():
            print(f"[WARN] Not found: {p}"); continue
        for fp in sorted(p.rglob("*.json")):
            if any(k in fp.parts for k in ("node_modules",".git","dist","build")): continue
            try: data = json.loads(fp.read_text(encoding="utf-8"))
            except Exception: continue
            repo_qs.extend(extract_questions(data, fp))

    exact_map, norm_map, tok_list = {}, {}, []
    for qid, txt, src in repo_qs:
        exact_map.setdefault(exact_key(txt), (qid, src))
        norm_map.setdefault(normalized_key(txt), (qid, src))
        tok_list.append((qid, src, content_tokens(txt)))

    exact_dups, norm_dups, sem_flags, total = [], [], [], 0
    for qf in sorted((Path(args.bundle_dir)/"content").rglob("questions.json")):
        for q in json.loads(qf.read_text(encoding="utf-8")):
            total += 1
            ek, nk, tk = exact_key(q["text"]), normalized_key(q["text"]), content_tokens(q["text"])
            if ek in exact_map:
                exact_dups.append({"candidateId": q["id"], "matchedId": exact_map[ek][0], "matchedFile": exact_map[ek][1]})
            elif nk in norm_map:
                norm_dups.append({"candidateId": q["id"], "matchedId": norm_map[nk][0], "matchedFile": norm_map[nk][1]})
            elif len(tk) >= 4:
                for mid, msrc, mt in tok_list:
                    if len(mt) >= 4 and jaccard(tk, mt) >= args.threshold:
                        sem_flags.append({"candidateId": q["id"], "matchedId": mid, "matchedFile": msrc, "jaccard": round(jaccard(tk, mt), 3)})
                        break

    rep = {
        "reposScanned": args.repo, "repoQuestionsIndexed": len(repo_qs), "batchQuestionsChecked": total,
        "exactDuplicatesFound": exact_dups, "normalizedDuplicatesFound": norm_dups, "semanticOverlapFlags": sem_flags,
        "summary": {"exact": len(exact_dups), "normalized": len(norm_dups), "semantic": len(sem_flags),
                    "safeToAdmitWithoutManualReview": not (exact_dups or norm_dups or sem_flags)},
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Indexed {len(repo_qs)} repo Qs | Checked {total} batch Qs | Exact={len(exact_dups)} Norm={len(norm_dups)} Sem={len(sem_flags)}")

if __name__ == "__main__":
    main()
