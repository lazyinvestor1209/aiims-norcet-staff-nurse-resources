"""Offline validation only. This pilot is intentionally not connected to any publisher."""
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
REVIEW_PINS={
    "nursing-visual-pilot-001": "b5d0fe02fffb8df55c894ac9335e921ddb81ebec638b17c3edb767440a004b7e",
    "nursing-visual-pilot-002": "56a958b2e87d126a27770978d19b4c3abda948c883d964056e0e8a7014c95543",
    "nursing-visual-pilot-003": "f1f249e4a8d814951a07a21d18f49e3da350e36a510bd7b3dc4741ff459761db",
    "nursing-visual-pilot-004": "518849ab06f862e762bbb7a5a64c636fc26168638064f4a8f3a05d27c8467acc"
}
ALLOWED_HOSTS={"medlineplus.gov","accessgudid.nlm.nih.gov","www.ncbi.nlm.nih.gov"}
TAGS={"svg","g","path","rect","ellipse","circle","line","polygon","polyline"}
ATTRS={"viewBox","width","height","rx","ry","x","y","cx","cy","r","d","fill","fill-opacity","stroke","stroke-width","stroke-linecap","stroke-linejoin","transform","points","x1","x2","y1","y2"}
NS="{http://www.w3.org/2000/svg}"
def digest(data):return hashlib.sha256(data).hexdigest()
def record_digest(record):
    return digest(json.dumps({k:v for k,v in record.items() if k!="record_sha256"},
        ensure_ascii=False,sort_keys=True,separators=(",",":")).encode())
def svg_guard(raw):
    if not isinstance(raw,bytes) or len(raw)>12000 or any(x in raw.lower() for x in
        (b"<!",b"<?",b"href",b"url(",b"script",b"onload",b"foreignobject",b"style")):
        raise ValueError("SVG contains unreviewed executable or answer-bearing content.")
    root=ET.fromstring(raw)
    if root.tag!=NS+"svg" or root.attrib!={"viewBox":"0 0 800 420","width":"800","height":"420"}:
        raise ValueError("Invalid original diagram dimensions.")
    for node in root.iter():
        if node.tag.removeprefix(NS) not in TAGS or not node.tag.startswith(NS) or node.text and node.text.strip():
            raise ValueError("Unapproved SVG tag/text could disclose the key.")
        if node.tail and node.tail.strip():
            raise ValueError("Unapproved SVG text.")
        if any(k not in ATTRS or re.search(r"(?:https?:|javascript:|data:|url\()",v,re.I) for k,v in node.attrib.items()):
            raise ValueError("Unapproved SVG attribute.")
    return root

def validate(manifest,read_asset):
    if manifest.get("version")!=1 or manifest.get("status")!="held-offline-pilot":
        raise ValueError("Pilot must remain held and versioned.")
    seen_ids=set();seen_assets=set();seen_stems=set();seen_hashes=set();keys=set()
    records=manifest["records"]
    for record in records:
        ident=record["id"];asset=record["asset"];stem=record["stem"];key=record["key"]
        if (ident not in REVIEW_PINS or ident in seen_ids or asset in seen_assets or stem in seen_stems
                or not re.fullmatch(r"assets/pilot-00[1-4]\.svg",asset)
                or record["difficulty"] not in ("Easy","Medium") or len(record["options"])!=4
                or any(not isinstance(x,str) or not x.strip() for x in record["options"])
                or len(set(record["options"]))!=4 or key not in ("A","B","C","D")
                or record["answer"]!=record["options"]["ABCD".index(key)]
                or record_digest(record)!=record["record_sha256"]
                or record["record_sha256"]!=REVIEW_PINS[ident]
                or not re.search(r"[\u0900-\u097f]",record["cue_hi"])
                or not record["explanation_en"] or not record["art_note"]):
            raise ValueError("Unreviewed question, key, evidence or narration.")
        raw=read_asset(asset);svg_guard(raw)
        if digest(raw)!=record["asset_sha256"] or record["asset_sha256"] in seen_hashes:
            raise ValueError("Unreviewed or duplicated image bytes.")
        if not record["sources"]:
            raise ValueError("No authoritative source recorded.")
        for source in record["sources"]:
            url=urlsplit(source["url"])
            if (url.scheme!="https" or url.hostname not in ALLOWED_HOSTS or not url.path
                    or url.username or url.password or not source["locator"] or not source["supports"]):
                raise ValueError("Unapproved source provenance.")
        seen_ids.add(ident);seen_assets.add(asset);seen_stems.add(stem);seen_hashes.add(record["asset_sha256"]);keys.add(key)
    if seen_ids!=set(REVIEW_PINS) or keys!=set("ABCD"):
        raise ValueError("Every distinct reviewed visual question and all four keyed positions are required.")
    return len(records)

def read_preview_payload(html):
    match=re.search(r'<script id="pilot-data" type="application/json">(.*?)</script>',html,re.S)
    if not match:raise ValueError("Unpinned preview data.")
    return json.loads(match.group(1))

def validate_preview(manifest,read_asset,html):
    payload=read_preview_payload(html)
    if payload["manifest"]!=manifest:
        raise ValueError("Preview question text differs from reviewed source.")
    if set(payload["svgs"])!={r["asset"].split("/")[-1] for r in manifest["records"]}:
        raise ValueError("Preview asset inventory differs.")
    for r in manifest["records"]:
        if payload["svgs"][r["asset"].split("/")[-1]].encode()!=read_asset(r["asset"]):
            raise ValueError("Preview image differs from original reviewed vector.")
    if not all(x in html for x in ('id="answer" class="answer" hidden','id="sources" class="sources" hidden',
            'connect-src \'none\'','OFFLINE REVIEW ONLY','No audio, publication')):
        raise ValueError("Preview must start with answers hidden and have no network connection.")
    return True

def main():
    manifest=json.loads((ROOT/"pilot.json").read_text(encoding="utf-8"))
    reader=lambda name:(ROOT/name).read_bytes()
    n=validate(manifest,reader)
    validate_preview(manifest,reader,(ROOT/"preview.html").read_text(encoding="utf-8"))
    print(f"Verified {n} held original visual question, source, asset and preview pins; no publication.")
if __name__=="__main__":main()
