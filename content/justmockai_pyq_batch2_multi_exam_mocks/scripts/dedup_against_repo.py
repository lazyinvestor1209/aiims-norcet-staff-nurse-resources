#!/usr/bin/env python3
"""Local 3-level duplicate scanner for JustMockAI PYQ Batch 2 against cloned repos.

Usage:
    python3 scripts/dedup_against_repo.py \
        --bundle-dir . \
        --repo /path/to/test-ai-platform \
        --repo /path/to/aiims-norcet-staff-nurse-resources \
        --output reports/local_repo_duplicate_audit.json
"""
import argparse
import json
import re
from pathlib import Path

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "in", "on", "of", "to", "for",
    "and", "or", "by", "with", "at", "from", "as", "which", "what", "who", "whom",
    "whose", "when", "where", "how", "following", "given", "below", "select",
    "option", "most", "appropriate", "correct", "statement", "that", "this", "be",
    "it", "its", "will", "would", "can", "into", "about", "there", "then", "than",
    "not", "no", "all", "some", "any", "each", "two", "one", "three", "four",
    "number", "value", "find", "called", "known", "used", "related", "same", "way",
}

def exact_key(text):
    return re.sub(r"\s+", " ", text.strip().lower())

def normalized_key(text):
    s = text.lower()
    s = re.sub(r"\d+", "<NUM>", s)
    s = re.sub(r"[^a-z\u0900-\u097f\s<>]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def content_tokens(text):
    words = re.findall(r"[a-z\u0900-\u097f]+", text.lower())
    return {w for w in words if len(w) > 2 and w not in STOPWORDS}

def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)

def extract_questions_from_obj(obj, source_path):
    items = []
    if isinstance(obj, list):
        for i, el in enumerate(obj):
            if isinstance(el, dict) and isinstance(el.get("text") or el.get("question"), str):
                txt = el.get("text") or el.get("question")
                qid = str(el.get("id") or f"{source_path}#{i}")
                items.append((qid, txt, str(source_path)))
    elif isinstance(obj, dict):
        if isinstance(obj.get("text") or obj.get("question"), str) and ("options" in obj or "choices" in obj):
            txt = obj.get("text") or obj.get("question")
            qid = str(obj.get("id") or str(source_path))
            items.append((qid, txt, str(source_path)))
        for v in obj.values():
            if isinstance(v, (list, dict)):
                items.extend(extract_questions_from_obj(v, source_path))
    return items

def load_repo_questions(repo_dirs):
    seen = []
    for rdir in repo_dirs:
        p = Path(rdir)
        if not p.exists():
            print(f"[WARN] Repo path not found: {p}")
            continue
        for fp in sorted(p.rglob("*.json")):
            if any(part in ("node_modules", ".git", "dist", "build") for part in fp.parts):
                continue
            try:
                data = json.loads(fp.read_text(encoding="utf-8"))
            except Exception:
                continue
            seen.extend(extract_questions_from_obj(data, fp))
    return seen

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle-dir", default=".", help="Path to extracted Batch 2 ZIP")
    ap.add_argument("--repo", action="append", required=True, help="Path to local cloned repo (repeatable)")
    ap.add_argument("--threshold", type=float, default=0.72, help="Jaccard semantic overlap threshold")
    ap.add_argument("--output", default="reports/local_repo_duplicate_audit.json")
    args = ap.parse_args()

    repo_qs = load_repo_questions(args.repo)
    exact_map, norm_map, tok_list = {}, {}, []
    for qid, txt, src in repo_qs:
        exact_map.setdefault(exact_key(txt), (qid, src))
        norm_map.setdefault(normalized_key(txt), (qid, src))
        tok_list.append((qid, src, content_tokens(txt)))

    bundle_dir = Path(args.bundle_dir)
    exact_dups, norm_dups, semantic_flags = [], [], []
    total_checked = 0

    for qfile in sorted((bundle_dir / "content").rglob("questions.json")):
        data = json.loads(qfile.read_text(encoding="utf-8"))
        for q in data:
            total_checked += 1
            ek = exact_key(q["text"])
            nk = normalized_key(q["text"])
            toks = content_tokens(q["text"])
            if ek in exact_map:
                mid, msrc = exact_map[ek]
                exact_dups.append({"candidateId": q["id"], "matchedId": mid, "matchedFile": msrc, "reason": "exact_text_match"})
            elif nk in norm_map:
                mid, msrc = norm_map[nk]
                norm_dups.append({"candidateId": q["id"], "matchedId": mid, "matchedFile": msrc, "reason": "normalized_text_match"})
            elif len(toks) >= 4:
                for mid, msrc, mtoks in tok_list:
                    if len(mtoks) >= 4:
                        sim = jaccard(toks, mtoks)
                        if sim >= args.threshold:
                            semantic_flags.append({
                                "candidateId": q["id"],
                                "matchedId": mid,
                                "matchedFile": msrc,
                                "jaccardSimilarity": round(sim, 3),
                            })
                            break

    report = {
        "reposScanned": args.repo,
        "repoQuestionsIndexed": len(repo_qs),
        "batchQuestionsChecked": total_checked,
        "exactDuplicatesFound": exact_dups,
        "normalizedDuplicatesFound": norm_dups,
        "semanticOverlapFlags": semantic_flags,
        "summary": {
            "exact": len(exact_dups),
            "normalized": len(norm_dups),
            "semantic": len(semantic_flags),
            "safeToAdmitWithoutManualReview": len(exact_dups) == 0 and len(norm_dups) == 0 and len(semantic_flags) == 0,
        },
    }
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Indexed {len(repo_qs)} repo questions; checked {total_checked} batch questions.")
    print(f"Exact: {len(exact_dups)}, Normalized: {len(norm_dups)}, Semantic flags: {len(semantic_flags)}")
    print(f"Report saved to {out_path}")

if __name__ == "__main__":
    main()
