"""Build the published chapter-source and image snapshot; audit local Markdown references."""
import json, re, shutil, posixpath, collections, tempfile, hashlib
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from html import unescape
root=Path(__file__).resolve().parent.parent
site=root/"website"
# Generate the exact public SSC compatibility catalog from reviewed source banks.
import subprocess
subprocess.run(["node",str(root/"deployment/holiday-special/release-proof.cjs")],check=True)
subprocess.run(["node", str(root/"deployment/ssc/build-catalog.cjs")], check=True)
subprocess.run(["node", str(root/"deployment/railway/build-catalog.cjs")], check=True)
from stage_mermaid import stage_mermaid
stage_mermaid(root)
repos=("lazyinvestor1209/aiims-norcet-staff-nurse-resources","priyankaverma12-RN12/aiims-norcet-staff-nurse-resources")
extensions={".svg",".png",".jpg",".jpeg",".gif",".webp",".avif",".bmp"}
files={p.relative_to(root).as_posix():p for p in (root/"Chapters").rglob("*") if p.is_file()}
files.update({p.relative_to(root).as_posix():p for p in (root/"Assets").rglob("*") if p.is_file()})
# Review holds are exact, digest-bound and reversible. Source bytes remain in Git.
publication_holds=json.loads((root/"deployment/publication-holds.json").read_text(encoding="utf-8"))
assert publication_holds["schema"]==1
held_paths={row["path"] for row in publication_holds["entries"]}
assert len(held_paths)==len(publication_holds["entries"])
for row in publication_holds["entries"]:
    source=files.pop(row["path"])
    raw=source.read_bytes()
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==row["blob"], "Publication hold source changed: "+row["path"]
directories=collections.defaultdict(dict)
assets=[]
# Publish exact-digest active and archived master papers only. Archived source
# bytes remain available for saved attempts and their original answer review.
# Unreleased master papers, Drafts, repository metadata and non-Markdown attachments stay excluded.
master_releases=json.loads((site/"master-mock-releases.json").read_text(encoding="utf-8"))
master_archives=json.loads((site/"master-mock-archives.json").read_text(encoding="utf-8"))
if not isinstance(master_releases,dict) or not isinstance(master_archives,dict):
    raise ValueError("Invalid master release or archive manifest")
master_sources=dict(master_releases)
for name,entry in master_archives.items():
    if name in master_sources or not isinstance(entry,dict) or set(entry)!={"digest","signature","successor"}:
        raise ValueError("Invalid or simultaneously active master archive: "+name)
    master_sources[name]=entry["digest"]
for name,digest in master_sources.items():
    if not re.fullmatch(r"Mock-Tests/(?:NORCET-12-Staff-Nurse-Test-Series-[0-9]{3}-100|NORCET-Mains-Test-Series-[0-9]{3}-160(?:-v(?:[2-9]|[1-9][0-9]))?)\.md",name):
        raise ValueError("Invalid master release path: "+name)
    p=root/name
    if not isinstance(digest,str) or p.is_symlink() or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError("Master release digest mismatch: "+name)
    files[name]=p
source_cache=site/"source-cache"
if source_cache.exists(): shutil.rmtree(source_cache)
source_count=0
for name,p in sorted(files.items()):
    if (name.startswith("Chapters/") or name in master_sources) and p.suffix.lower()==".md" and not p.is_symlink():
        dest=source_cache/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,dest)
        source_count+=1
    parts=name.split("/")
    for i in range(1,len(parts)):
        parent="/".join(parts[:i]); child="/".join(parts[:i+1]); kind="file" if i==len(parts)-1 else "dir"
        if kind=="dir" or p.suffix.lower()==".md":
            directories[parent][child]={"name":parts[i],"path":child,"type":kind}
    if p.suffix.lower() in extensions:
        assets.append(name); dest=site/"media-cache"/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
def local_target(raw,doc):
    raw=unescape(raw).strip().strip("<>")
    if not raw or raw.startswith("#"): return None
    u=urlsplit(raw); path=unquote(u.path)
    if u.netloc:
        pre=next((p for repo in repos if path.lower().startswith(p:="/"+repo.lower()+"/")),None)
        if u.hostname not in ("github.com","raw.githubusercontent.com") or pre is None: return None
        rest=path[len(pre):]
        m=re.match(r"(?:(?:blob|raw|tree)/)?(?:refs/heads/)?main/(.*)",rest)
        return posixpath.normpath(m.group(1)) if m else None
    if u.scheme: return None
    if path.lstrip("/").startswith("Chapters/") or path.startswith("/Assets/"): return posixpath.normpath(path.lstrip("/"))
    return posixpath.normpath(posixpath.join(posixpath.dirname(doc),path))
# Sanitize the learner-facing projection only; keep the canonical original README unchanged.
respiratory=source_cache/"Chapters/Respiratory-System/README.md"
text=respiratory.read_text(encoding="utf-8")
text,count=re.subn(r"(?ms)^## External Practice Tests\n.*?(?=^## Day 4)", "## External practice resources\n\nSome external material is temporarily unavailable while source and answer review is completed. Existing local study history is retained.\n\n",text,count=1)
assert count==1, "Respiratory public hold notice source changed"
respiratory.write_text(text,encoding="utf-8")
# Keep the active assembled Mock 01 and hide unreleased Mock 02 source fragments.
eye_plan=source_cache/"Chapters/Eye-and-ENT-Nursing/Mock-Tests/Eye-and-ENT-Nursing-Mock-Test-Plan.md"
text=eye_plan.read_text(encoding="utf-8")
text,count=re.subn(r"(?m)^\| 2 \| 120 \|.*$", "| 2 | 120 | Not yet published |",text,count=1)
assert count==1, "Eye/ENT draft plan changed"
text,marker,_=text.partition("## Mock-exclusive draft checkpoint")
assert marker, "Eye/ENT editorial checkpoint changed"
assert "Eye-and-ENT-Nursing-Mock-Test-01-120-MCQs.md" in text, "Assembled Mock 01 must remain available"
eye_plan.write_text(text.rstrip()+"\n",encoding="utf-8")
# The editorial audit found these exact nonofficial exam-reference URLs in two
# original Cardiovascular guides. Do not distribute the links as study sources.
# Retain original Git bytes, descriptive attribution and all question identities.
reference_projections = [
  {
    "path": "Chapters/Cardiovascular-System/Concepts/Cardiovascular-System-Master-Guide.md",
    "blob": "caab4d72062cded462419b2294121aa1d8c468b3",
    "urls": [
      {
        "url": "https://hpgeneralstudies.com/solved-paper-hp-staff-nurse-exam-2020-hpssc-hamirpur-part-1/",
        "occurrences": 1
      },
      {
        "url": "https://ramanacademy.in/hp-staff-nurse-previous-year-question-papers/",
        "occurrences": 1
      },
      {
        "url": "https://himexam.com/hp-staff-nurse-previous-question-papers-pdf-download/",
        "occurrences": 2
      },
      {
        "url": "https://myeducationwire.b-cdn.net/wp-content/uploads/2025/02/AIIMS_NORCET_2023_Question-Paper.pdf",
        "occurrences": 1
      },
      {
        "url": "https://allnursingjobs4u.blogspot.com/2020/04/pgi-staff-nurse-previous-year-question.html",
        "occurrences": 1
      },
      {
        "url": "https://ramanacademy.in/previous-papers/staff-nurse-hpssc-october-2020/",
        "occurrences": 2
      },
      {
        "url": "https://nextnurse.in/pyq/pgimer-nursing-officer/pgimer-nursing-officer-pgimer-no-2020",
        "occurrences": 1
      },
      {
        "url": "https://testbook.com/question-answer/ecg-given-below-is-of--6298516cf77ee164918a8c21",
        "occurrences": 1
      },
      {
        "url": "https://testbook.com/question-answer/cardiac-output-is-increased-in-case-of--62c539c4c6e14093ce29e619",
        "occurrences": 1
      },
      {
        "url": "https://testbook.com/question-answer/what-is-the-major-goal-of-nursing-care-for-a-clien--677d2fa6264e0b0fee707bfa/amp",
        "occurrences": 1
      },
      {
        "url": "https://www.scribd.com/document/1057778094/SGPGI-Nursing-Officer-Question-Paper-28-Feb-2024-Shift-1",
        "occurrences": 1
      }
    ]
  },
  {
    "path": "Chapters/Cardiovascular-System/Concepts/Extra-High-Yield-Concepts-and-MCQs.md",
    "blob": "4fda5febb11061930020f386c414030860eb82aa",
    "urls": [
      {
        "url": "https://www.snowstudy.in/wp-content/uploads/2022/09/Staff-Nurse-933-Post-Code-Question-Paper.pdf#page=10",
        "occurrences": 1
      }
    ]
  }
]
for projection in reference_projections:
    name=projection["path"]
    raw=files[name].read_bytes()
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==projection["blob"], "Reviewed reference source changed: "+name
    public_md=source_cache/name
    projected=public_md.read_text(encoding="utf-8")
    for entry in projection["urls"]:
        url=entry["url"]
        assert projected.count(url)==entry["occurrences"], "Reviewed external reference occurrence changed: "+name
        pattern=r"(?<!!)\[([^\]\n]*)\]\(\s*"+re.escape(url)+r"\)"
        projected=re.sub(pattern,lambda m: "unverified exam reference" if m.group(1).strip().lower()=="here" else m.group(1),projected)
        projected=projected.replace(url,"unverified secondary transcription (official key not verified)")
        assert url not in projected
    public_md.write_text(projected,encoding="utf-8")
print("REFERENCE PROJECTION:",sum(len(p["urls"]) for p in reference_projections),"reviewed unofficial URLs /",sum(e["occurrences"] for p in reference_projections for e in p["urls"]),"occurrences removed from public guides",flush=True)
# Remove links to exact held resources or their now-empty folder, including old Markdown cross-links.
held_routes=held_paths|{p.rstrip("/") for p in publication_holds["folderAliases"]}
for public_md in source_cache.rglob("*.md"):
    name=public_md.relative_to(source_cache).as_posix()
    original=public_md.read_text(encoding="utf-8")
    def remove_held_link(match):
        try: dest=local_target(match.group(2),name)
        except ValueError: return match.group(0)
        return "Resource unavailable" if dest and dest.rstrip("/") in held_routes else match.group(0)
    projected=re.sub(r"(?<!!)\[([^\]\n]*)\]\(\s*(<[^>\n]+>|[^\s)\n]+)\)",remove_held_link,original)
    if projected!=original: public_md.write_text(projected,encoding="utf-8")
for held in held_paths:
    assert not (source_cache/held).exists(), "Held source escaped publication"
assert not any(p.rstrip("/") in held_routes for p in directories), "Held directory escaped publication"
missing=[];invalid_svg=[];chart_count=0;image_refs=0;link_refs=0;md_count=0;chart_samples=[];charts=[]
for name,p in sorted(files.items()):
    if p.suffix.lower()==".svg":
        try: ET.parse(p)
        except ET.ParseError as e: invalid_svg.append({"path":name,"error":str(e)})
    if p.suffix.lower()!=".md":continue
    md_count+=1;s=(source_cache/name).read_text(encoding="utf-8",errors="replace") if (source_cache/name).is_file() else p.read_text(encoding="utf-8",errors="replace")
    for m in re.finditer(r"(?m)^ *\x60\x60\x60mermaid[^\n]*\n([\s\S]*?)^ *\x60\x60\x60",s):
        chart_count+=1
        charts.append({"document":name,"source":m.group(1)})
        if len(chart_samples)<6: chart_samples.append(name)
    # Inline Markdown and HTML attributes; external sites and fragment anchors are not certified by this scan.
    refs=[(m.group(1)=="!",m.group(2)) for m in re.finditer(r"(!?)\[[^\]\n]*\]\(\s*(<[^>\n]+>|[^\s)\n]+)",s)]
    refs += [(True,m.group(1)) for m in re.finditer(r"<img\b[^>]*\bsrc\s*=\s*[\"']([^\"']+)",s,re.I)]
    for image,ref in refs:
        if image:image_refs+=1
        else:link_refs+=1
        try: dest=local_target(ref,name)
        except ValueError:continue
        if dest is None:continue
        if dest not in files and dest not in directories and not (root/dest).is_file() and not (root/dest).is_dir():
            missing.append({"document":name,"reference":ref,"target":dest,"type":"image" if image else "link"})
assert (source_cache/"Chapters/NORCET-Full-Chapter-Index.md").is_file(), "Missing reader index snapshot"
print("CHAPTER SOURCE SNAPSHOT:",source_count,"Markdown files (including reviewed root series where available)",flush=True)
catalog={"directories":{k:list(v.values()) for k,v in directories.items()},"asset_count":len(assets),"assets":assets}
(site/"site-catalog.json").write_text(json.dumps(catalog,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
report={"markdown_documents":md_count,"assets_copied":len(assets),"image_references":image_refs,"link_references":link_refs,"mermaid_blocks":chart_count,"missing_references":missing,"invalid_svg":invalid_svg,"mermaid_examples":chart_samples}
(site/"source-audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
(Path(tempfile.gettempdir())/"nursing-mermaid-audit.json").write_text(json.dumps(charts,ensure_ascii=False),encoding="utf-8")
print("SITE AUDIT:",json.dumps({k:v for k,v in report.items() if k not in ("missing_references","invalid_svg","mermaid_examples")}),"missing references:",len(missing),"invalid SVG:",len(invalid_svg),flush=True)
for item in (missing+invalid_svg):print("SOURCE ISSUE:",json.dumps(item,ensure_ascii=False),flush=True)

# Inventory is generated from this exact checkout, not from filenames or headline claims.
import subprocess
# Link-only redaction must not change question stems/options/keys, IDs, scoring
# signature, normalized practice identities or question-slot counts.
identity_script = r"""
const fs = require('node:fs'), assert = require('node:assert/strict');
const [quiz,progress,routine,original,projected]=process.argv.slice(1);
const {parseBank,bankSignature}=require(quiz), {countSlots}=require(progress), {practiceKey}=require(routine);
const a=fs.readFileSync(original,'utf8'),b=fs.readFileSync(projected,'utf8');
const left=parseBank(a),right=parseBank(b);
assert.equal(countSlots(a),countSlots(b));
assert.equal(left.total,right.total);
assert.equal(left.rejected.length,right.rejected.length);
assert.equal(bankSignature(left.items),bankSignature(right.items));
assert.deepEqual(left.items.map(practiceKey),right.items.map(practiceKey));
"""
for projection in reference_projections:
    name=projection["path"]
    subprocess.run(['node','-e',identity_script,str(site/'quiz.js'),str(site/'progress.js'),str(site/'routine.js'),str(files[name]),str(source_cache/name)],check=True)
subprocess.run(['node',str(site/'build-metrics.cjs')],check=True)
# Compiled caches use the projected content too; assert no reviewed URL escaped.
for projection in reference_projections:
    cache=site/"question-bank-cache"/(projection["path"]+".json")
    if cache.is_file():
        compiled=cache.read_text(encoding="utf-8")
        assert all(entry["url"] not in compiled for entry in projection["urls"]), "Unofficial reference escaped question cache"

# Structured question presentation indexes use the same exact active parser identities.
subprocess.run(['node',str(site/'build-question-index.cjs')],check=True)
# Only the exact released three-bank cohort receives JSON-first runtime payloads.
# The original sources and all catalogue identities remain preserved.
subprocess.run(['node',str(root/'deployment/nursing/structured-bank-pilot/build-canonical-reader-release.cjs')],check=True)

# Publish native indexable chapter landing pages from this exact inventory.
subprocess.run(['python3',str(site/'build-chapter-landings.py')],check=True)
subprocess.run(['python3',str(site/'build-nursing-study-routes.py')],check=True)
subprocess.run(['python3',str(site/'build-progress-routes.py')],check=True)

# Static SSC public guides are derived from the already validated SSC catalog.
subprocess.run(["python3", str(site/"build-ssc-landings.py")], check=True)

# Exact private Railway practice routes, never listed in the public sitemap.
subprocess.run(["python3", str(site/"build-railway-landings.py")], check=True)
