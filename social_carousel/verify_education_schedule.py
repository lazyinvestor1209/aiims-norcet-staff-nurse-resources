"""Real, non-publishing readiness for the approved 08/13/20 carousel schedule."""
import datetime as dt
from collections import Counter
from publisher import ROOT,fresh_state,prepare_slot,remember_questions,load_bank
from education_schedule import LESSONS,MORNING_LESSONS,VISUAL_LESSONS
from image_questions import load_images

def main():
    bank=load_bank(ROOT);ledger=fresh_state()
    concepts=set();diagrams=set();question_ids=set()
    # Simulate ten complete days on an isolated ledger, never a real publish.
    for i in range(10):
        day=dt.date(2026,12,30)+dt.timedelta(days=i)
        for hour in (8,13,20):
            q,slides,cap,meta,evidence=prepare_slot(bank,ledger,hour,day,ROOT)
            assert len(slides)==6 and all(im.size==(1080,1350) for im in slides)
            assert meta["evidence"] and len(cap)<=2200
            assert not any(k.startswith("paired_") for k in meta)
            if hour in (8,20):
                assert not q and meta["content_mode"]=="concept" and not meta["questions"] and not meta["stems"]
                assert meta["concept_id"] not in concepts
                concepts.add(meta["concept_id"])
            else:
                assert meta["content_mode"]=="image" and meta["image_id"]==q[0].id
                assert meta["image_asset_blob"] not in diagrams and len(q)==3
                assert Counter(x.difficulty for x in q)=={"Easy":2,"Medium":1}
                assert q[-1].difficulty=="Easy" and not ({x.id for x in q}&question_ids)
                assert "original reviewed schematic" in cap
                diagrams.add(meta["image_asset_blob"])
                question_ids.update(x.id for x in q)
                remember_questions(ledger,q,bank)
            ledger["slots"][f"{day.isoformat()}-{hour:02d}"]={"status":"reserved",**meta}
    assert len(concepts)==20 and len(diagrams)==10 and len(question_ids)==30
    # Exhaustion must never substitute a different format or recycle.
    exhausted=fresh_state()
    for i,item in enumerate(load_images(ROOT)):
        exhausted["slots"][str(i)]={"image_asset_blob":item.asset_blob}
        remember_questions(exhausted,[item.question])
    try:prepare_slot(bank,exhausted,13,dt.date(2026,12,30),ROOT)
    except RuntimeError as exc: assert "No unused reviewed image" in str(exc)
    else:raise AssertionError("Exhausted image reserve did not fail closed.")
    exhausted=fresh_state()
    for i,lesson in enumerate((*LESSONS,*MORNING_LESSONS,*VISUAL_LESSONS)):
        exhausted["slots"][str(i)]={"concept_id":lesson["id"]}
    try:prepare_slot(bank,exhausted,8,dt.date(2026,12,30),ROOT)
    except RuntimeError as exc: assert "No unused reviewed concept" in str(exc)
    else:raise AssertionError("Exhausted concept reserve did not fail closed.")
    print(f"Verified {len(concepts)} distinct unpaired concepts, {len(diagrams)} distinct original image MCQ carousels, {len(question_ids)} question IDs; exhausted reserves fail closed. No publication.")
if __name__=="__main__":main()
