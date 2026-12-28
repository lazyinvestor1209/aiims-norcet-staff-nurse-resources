"""Extract only independently adapted, source-linked questions from the existing bank.

No external LLM, no invented exam provenance, no new medical claims.
Conservative extraction intentionally skips unsupported document formats.
"""
from dataclasses import dataclass
from pathlib import Path
import re, hashlib, unicodedata

HEAD = re.compile(r"^###\s+(?:PYQ|Q)\s*\d+[.)]\s+(.+)$", re.M)
OPT = re.compile(r"^\s*(?:-\s+)?(?:\*\*)?([ABCD])[.)](?:\*\*)?\s+(.+)$", re.M)
KEY = re.compile(r"^\*\*Correct(?: answer)?:\s*([ABCD])[.)]\s+(.+?)\*\*\s*$", re.M | re.I)
DIFFICULTY = re.compile(r"^\s*(?:[-+\*]\s+)?(?:\*\*)?Difficulty(?:\*\*)?\s*:\s*(?:\*\*)?\s*(?:[🟢🟡🔴]\s*)?(Easy|Medium|Difficult|Hard)\b", re.M | re.I)
URL = re.compile(r"https://[^\s)\]>]+")
AUTH = re.compile(r"https://(?:[^/]+\.)?(?:gov\.in|gov|nic\.in|who\.int|ac\.in|edu|nhs\.uk|jointcommission\.org|sctimst\.ac\.in)(?:/|$)",re.I)

def plain(s):
    return re.sub(r"\s+", " ", s.replace("**","").replace("__","").replace("`","")).strip()

def fingerprint(text):
    return hashlib.sha256(normalized_stem(text).encode()).hexdigest()

def normalized_stem(text):
    return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",text).casefold()))

@dataclass(frozen=True)
class Question:
    id: str
    stem: str
    options: tuple
    letter: str
    explanation: str
    tip: str
    exam: str
    label: str
    subject: str
    evidence: tuple
    path: str
    difficulty: str = "Unclassified"
    @property
    def stem_hash(self): return fingerprint(self.stem)

def extract(path, root):
    rel=path.relative_to(root).as_posix()
    subject=path.parts[-3].replace("-"," ")
    if len(subject)>35: return []
    raw=path.read_text(encoding="UTF-8")
    heads=list(HEAD.finditer(raw))
    if not heads: return []
    found=[]
    for i,m in enumerate(heads):
        block=raw[m.end():heads[i+1].start() if i+1<len(heads) else len(raw)]
        opening=block.split("<details",1)
        if len(opening)!=2: continue
        before,after=opening
        # Trust explicit question metadata only; never infer difficulty from a
        # short stem or from the difficulty of a neighbouring question.
        difficulties={"Difficult" if x.lower()=="hard" else x.capitalize() for x in DIFFICULTY.findall(before)}
        difficulty=difficulties.pop() if len(difficulties)==1 else "Unclassified"
        body=after.split("</details>",1)[0]
        if re.search(r"\b(?:hold|withdrawn|retracted|do not publish|incorrect key)\b",before,re.I): continue
        opts=OPT.findall(before); key=KEY.search(body)
        if len(opts)!=4 or [x[0] for x in opts]!=list("ABCD") or not key: continue
        options=tuple(plain(x[1]) for x in opts)
        letter=key[1].upper()
        if plain(key[2]).casefold()!=options["ABCD".index(letter)].casefold(): continue
        # Strictly use published, independently worded, official-source adaptations;
        # reported questions need explicit recall/source links and clinical verification.
        meta=next((plain(x) for x in before.splitlines() if re.search(r"source-based adaptation of official item|memory-based adaptation",x,re.I)), "")
        original = not meta and '/MCQs/' in rel and bool(re.search(r'Original practice',before,re.I))
        if not meta and not original: continue
        meta=re.sub(r"^[^\w]+","",meta)
        official=bool(re.search("source-based adaptation of official item",meta,re.I))
        recall=bool(re.search("memory-based adaptation",meta,re.I))
        if not (official or recall or original): continue
        if official:
            source=next((x for x in body.splitlines() if "Source locator:" in x),"")
            if not source or not any(AUTH.search(u) for u in URL.findall(source)): continue
        elif recall:
            source=next((x for x in body.splitlines() if "Reported " in x and "question]" in x),"")
            if not source or not URL.search(source): continue
            # No guessed provenance, indexed-only sources, or unretrieved source claims.
            if not re.search(r"direct(?:ly)? (?:retrieved|inspected)|direct (?:non-AMP )?page",raw,re.I): continue
        else:
            source=''
        clinical_lines=[x for x in body.splitlines() if re.search("clinical reference|academic reference|WHO reference|clinical source|academic and clinical reference",x,re.I)]
        clinical=[u for line in clinical_lines for u in URL.findall(line) if AUTH.search(u)]
        if not clinical: continue
        evidence=tuple(dict.fromkeys(URL.findall(source)+clinical))
        correct_line=next((x for x in body.splitlines() if re.match(r"^\s*-\s+\*\*"+letter+r"(?:\.|\s*\(Correct\):)\*\*",x,re.I)), "")
        explanation=re.sub(r"^\s*-\s*\*\*[ABCD](?:\.|\s*\(Correct\):)\*\*\s*(?:Correct:\s*)?","",correct_line,flags=re.I)
        tip_line=next((x for x in body.splitlines() if x.startswith("**Exam clue:**")), "")
        tip=plain(tip_line.removeprefix("**Exam clue:**"))
        if original and not explanation:
            m_correct=re.search(r"^\s*-\s*\*\*"+letter+r":\*\*\s*(.+)$",body,re.M)
            if m_correct: explanation=m_correct.group(1)
        explanation=plain(explanation)
        stem=plain(m[1])
        if not (25<=len(explanation)<=480 and 5<=len(tip)<=150 and len(stem)<=260 and all(1<=len(o)<=160 for o in options)): continue
        if re.search(r"\b(?:hai|hain|mein|karo|karna|hota|liye|kaise|kyunki)\b",explanation,re.I): continue
        if official:
            exam=re.split(r"\s+—\s+",meta,1)[0]
            suffix="Source-based"
        elif recall:
            # Some files include inline difficulty and priority; recover just the exam portion.
            exam=re.split(r"\s+—\s+|\s*\(memory-based adaptation\)",meta.split("·")[-1].strip(),1)[0]
            exam=re.sub(r"^[^\w]+","",exam)
            suffix="Recall-based"
        else:
            exam='NORCET-style practice'; suffix=''
        if not original and not re.search(r"\b(?:19|20)\d\d\b",exam): continue
        short=exam.replace("AIIMS ","").replace("Nursing Officer","NO").replace("Staff Nurse","SN")
        short=re.sub(r"\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+","",short,flags=re.I)
        label=f"{short} · {suffix}" if suffix else short
        if len(label)>57 or not exam: continue
        stable=re.search(r"^\*\*Question ID:\*\*\s*(\S+)",before,re.M)
        qid=stable[1] if stable else fingerprint(rel+" "+stem)
        if len(set(fingerprint(o) for o in options))!=4: continue
        found.append(Question(qid,stem,options,letter,explanation,tip,exam,label,subject,evidence,rel,difficulty))
    return found

def load_bank(root):
    root=Path(root)
    results=[]
    for path in sorted((root/"Chapters").glob("*/Previous-Year-Questions/*.md"))+sorted((root/"Chapters").glob("*/MCQs/*.md")):
        if any(x in path.name.lower() for x in ("draft","hold","gap","index","register","readme")): continue
        results.extend(extract(path,root))
    # Build original MCQs from the curated reference-backed fact reserve at runtime.
    # Existing adapted/recall questions retain priority and their stable IDs.
    from fact_bank import load_facts
    results.extend(load_facts(root))
    by_stem={}; ids=set()
    for q in results:
        if q.id not in ids and q.stem_hash not in by_stem:
            ids.add(q.id); by_stem[q.stem_hash]=q
    return list(by_stem.values())

