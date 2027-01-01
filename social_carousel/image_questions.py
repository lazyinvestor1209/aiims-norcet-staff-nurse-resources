"""Original, reviewed website instrument diagrams for the 11:00 carousel.

The exact source bank and original approved SVG blobs are pinned. An edited
source or graphic requires re-review; the runner never downloads artwork.
"""
from dataclasses import dataclass
from hashlib import sha1
from io import BytesIO
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw
import approved_template as theme
from question_bank import Question, fingerprint, normalized_stem

BASE=Path("Chapters/Perioperative-Nursing")
BANK=BASE/"MCQs/Image-Based-Surgical-Instrument-Recognition-10-MCQs.md"
BANK_BLOB="f3f3638f2acfbbca1d5aa4d5352374fc4a2d0586"
ASSET_BLOBS={
    "001":"d4bdfb297be590880494e034846e26ed7b538b66",
    "002":"2d783a987b830f6e4b3a8ecfc0d04b6fcabbfaac",
    "003":"badf7403fd08439f6bc60ed0e7f0e880789d7c30",
    "004":"3a289f52654283424c0126abfeaaa1ac49a2ee9c",
    "005":"372fb0a2b049956e9e1b735d671222ce68c4c774",
    "006":"c5501e5c50836a6a01a0a4bdc66b04dd40a8e349",
    "007":"6cdb34ce7399723b1180e16dbc1827d63f52855e",
    "008":"d292babdff9efba3b858c62306e21ae4a9a8b2ea",
    "009":"4ad8028084fab601cd67c45d3f684da247b53a9b",
    "010":"b1f534d01f8e3ac1ac9a8fb70c39bc70a655e417",
}
TIPS={
    "001":"Recognize the large oval openings.",
    "002":"Recognize the opposed pointed hooks.",
    "003":"Recognize the fine tube and control vent.",
    "004":"Recognize the angled arms and short gripping ends.",
    "005":"Recognize the mixed groove directions.",
    "006":"Recognize the long gently curved jaws.",
    "007":"Compare the hook and multiple-prong patterns.",
    "008":"Recognize the full-length transverse grooves.",
    "009":"Recognize the flattened blunt foot.",
    "010":"Recognize the widened perforated sleeve."
}

@dataclass(frozen=True)
class ImageItem:
    question: Question
    asset: Path
    asset_blob: str
    data: bytes

def blob_sha(data):
    # Git object identity, not a replacement for the existing source review.
    return sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()

def validate_svg(data):
    if len(data)>15000 or any(x in data.lower() for x in (b"<!",b"href",b"url(",b"<?",b"onload")):
        raise ValueError("Unapproved SVG content.")
    root=ET.fromstring(data)
    ns="{http://www.w3.org/2000/svg}"
    if root.tag!=ns+"svg" or root.get("viewBox")!="0 0 640 300" or root.get("width")!="640" or root.get("height")!="300":
        raise ValueError("Unapproved SVG dimensions.")
    allowed_tags={ns+x for x in ("svg","g","path","rect","ellipse","circle","text","line","polygon","polyline")}
    allowed_attrs={"viewBox","width","height","rx","ry","x","y","cx","cy","r","d","fill","stroke","stroke-width","stroke-linecap","stroke-linejoin","transform","font-family","font-size","font-weight","text-anchor","points","x1","x2","y1","y2"}
    for el in root.iter():
        if el.tag not in allowed_tags or any(k not in allowed_attrs for k in el.attrib): raise ValueError("Unapproved SVG tag or attribute.")
        if el.text and el.text.strip() and (el.tag!=ns+"text" or el.text.strip() not in ("X","Y")):
            raise ValueError("Diagram text could leak an answer.")
    return root

def parse_reviewed_bank(data):
    if blob_sha(data)!=BANK_BLOB: raise RuntimeError("Image source changed; review before publishing.")
    raw=data.decode("utf-8")
    heads=list(re.finditer(r"^### Q([0-9]{3})\. (.+)$",raw,re.M))
    if [m.group(1) for m in heads]!=list(ASSET_BLOBS): raise RuntimeError("Unexpected reviewed question identities.")
    for i,m in enumerate(heads):
        n,stem=m.groups();block=raw[m.end():heads[i+1].start() if i+1<len(heads) else len(raw)]
        difficulty=re.search(r"^\*\*Difficulty:\*\* (Easy|Medium)$",block,re.M)
        image=re.search(r"^!\[[^]]+\]\(\.\./Assets/(ibq-pilot-[0-9]{3}\.svg)\)$",block,re.M)
        before,after=block.split("<details>",1)
        opts=re.findall(r"^- \*\*([ABCD])\.\*\* (.+)$",before,re.M)
        key=re.search(r"^\*\*Correct: ([ABCD])\. (.+)\*\*$",after,re.M)
        if not difficulty or not image or image[1]!=f"ibq-pilot-{n}.svg" or not key or [x[0] for x in opts]!=list("ABCD"):
            raise RuntimeError("Reviewed image question no longer matches expected format.")
        options=tuple(x[1] for x in opts);letter=key[1]
        if options["ABCD".index(letter)]!=key[2] or len({fingerprint(o) for o in options})!=4:
            raise RuntimeError("Reviewed image key mismatch.")
        exp=re.search(r"^- \*\*"+letter+r"\.\*\* Correct[.:]\s*(.+)$",after,re.M)
        ref_line=re.search(r"^\*\*Clinical reference:\*\* (.+)$",after,re.M)
        if not exp or not ref_line: raise RuntimeError("Reviewed image rationale or reference missing.")
        links=tuple(re.findall(r"https://[^)\s]+",ref_line[1]))
        if not links or not all(u.startswith(("https://www.sklarcorp.com/","https://www.medline.com/","https://surgical-instruments.bbraun.com/")) for u in links):
            raise RuntimeError("Unapproved instrument reference.")
        q=Question("site-image-"+n,stem,options,letter,exp[1],TIPS[n],"NORCET-style practice","Original image practice","Perioperative Nursing",links,BANK.as_posix(),difficulty[1])
        yield n,q

def load_images(root):
    root=Path(root).resolve()
    items=[]
    for n,q in parse_reviewed_bank((root/BANK).read_bytes()):
        relative=BASE/"Assets"/f"ibq-pilot-{n}.svg"
        path=(root/relative).resolve()
        if not path.is_relative_to(root): raise RuntimeError("Unapproved asset location.")
        raw=path.read_bytes()
        if blob_sha(raw)!=ASSET_BLOBS[n]: raise RuntimeError("Original diagram changed; review before publication.")
        validate_svg(raw)
        items.append(ImageItem(q,relative,ASSET_BLOBS[n],raw))
    from additional_image_bank import load_additional_images
    items.extend(load_additional_images(root,ImageItem,validate_svg,blob_sha))
    if len({x.question.id for x in items})!=len(items) or len({x.asset_blob for x in items})!=len(items):
        raise RuntimeError("Repeated diagram identity across reviewed banks.")
    return items

def choose_image(items,ledger,history,near_duplicate):
    used=set(ledger["used_ids"]);stems=set(ledger["used_stems"])
    used_assets={entry.get("image_asset_blob") for entry in ledger.get("slots",{}).values()}
    candidates=[x for x in items if x.question.id not in used and x.question.stem_hash not in stems and x.asset_blob not in used_assets
                and not any(near_duplicate(normalized_stem(x.question.stem),old) for old in history)]
    if not candidates: raise RuntimeError("No unused reviewed image questions. No publication.")
    if len(candidates)-1<3: print(f"IMAGE_RESERVE_LOW: {len(candidates)-1} unused eligible diagrams after selection.",flush=True)
    return candidates[0]

# Broad, neutral topic names; never identify the answer in the heading.
IMAGE_TOPICS = {
    "social-image-fowler-position-v1": "Patient positioning",
    "social-image-tracheostomy-v1": "Airway equipment",
    "social-image-chest-drain-level-v1": "Chest drainage",
    "social-image-colostomy-v1": "Stoma care",
    "social-image-foley-balloon-v1": "Urinary equipment",
    "social-image-gallbladder-v1": "Abdominal anatomy",
    "social-image-pulse-oximeter-v1": "Bedside monitoring",
    "social-image-sagittal-plane-v1": "Body planes",
    "social-image-reservoir-mask-v1": "Oxygen equipment",
    "social-image-blood-pressure-arm-v1": "Vital signs",
}

def image_topic(item):
    q=item.question
    topic="Surgical instruments" if q.id.startswith("site-image-") else IMAGE_TOPICS[q.id]
    answer=normalized_stem(q.options["ABCD".index(q.letter)])
    if not answer or (" "+answer+" ") in (" "+normalized_stem(topic)+" "):
        raise ValueError("Image topic discloses the answer.")
    return topic

def render_image_question(item, *, topic=None):
    q=item.question
    # Only exact pinned source-approved vector content is rendered; no network.
    validate_svg(item.data)
    out=subprocess.run(["inkscape","--pipe","--export-type=png","--export-filename=-","--export-width=1280"],input=item.data,
                       stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,timeout=10)
    graphic=Image.open(BytesIO(out.stdout)).convert("RGB")
    if graphic.size!=(1280,600): raise ValueError("Diagram renderer size mismatch.")
    im=theme.bg(); d=ImageDraw.Draw(im); theme.header(im,d,topic or q.subject)
    theme.exam_label(d,q.label);theme.tx(d,(1016,202),"IMAGE QUESTION",20,theme.MUTED,True,"rt")
    theme.difficulty_badge(d,q.difficulty,243)
    for size in (42,38,34):
        lines=theme.wrap(d,q.stem,size,952,True)
        if len(lines)*size*1.20<=108 and all(theme.tw(d,line,size,True)<=952 for line in lines): break
    else: raise ValueError("Image stem too long.")
    theme.para(d,64,277,q.stem,size,952,theme.INK,True,1.20)
    theme.rr(d,(64,407,1016,729),23,theme.WHITE,theme.BORDER,2)
    graphic.thumbnail((670,314),Image.Resampling.LANCZOS)
    im.paste(graphic,((1080-graphic.width)//2,568-graphic.height//2))
    y=748
    for index,option in enumerate(q.options):
        theme.rr(d,(64,y,1016,y+80),16,theme.WHITE,theme.BORDER,2)
        theme.rr(d,(86,y+13,140,y+67),14,theme.SKY)
        theme.tx(d,(113,y+40),"ABCD"[index],27,theme.BRAND,True,"mm")
        for size in (32,29,26):
            lines=theme.wrap(d,option,size,810,True)
            if len(lines)*size*1.13<=73 and all(theme.tw(d,line,size,True)<=810 for line in lines): break
        else: raise ValueError("Image question option too long.")
        theme.para(d,165,y+int((80-len(lines)*size*1.13)/2)+2,option,size,810,theme.INK,True,1.13)
        y+=92
    assert y<=1120
    theme.tx(d,(64,1144),"Observe the shape, then swipe for the answer.",25,theme.BRAND,True)
    theme.footer(d,1)
    return im
