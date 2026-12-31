"""Real, non-publishing readiness for the approved educational schedule."""
import datetime as dt
from publisher import ROOT,fresh_state,prepare_slot,remember_questions,load_bank,near_duplicate,historical_stems
from education_schedule import paired_question_for_day
from paired_topics import PAIRS, future_pair_ids

def main():
    bank=load_bank(ROOT);ledger=fresh_state()
    used=set()
    from daily_reel_publisher import eligible_facts
    from daily_reel_preview import candidates, question_frame, answer_frame, design
    protected=future_pair_ids(ledger)
    assert protected and not set(q.id for q in eligible_facts(ROOT,ledger,bank)) & protected
    assert not set(q.id for q in candidates(ROOT,ledger)) & protected
    for aid in ("fact:skeletal-synovial-lubrication","fact:ipc-before-contact"):
        anchor=next(q for q in bank if q.id==aid)
        assert anchor.difficulty=="Easy" and aid in protected
        assert question_frame(design.background(),anchor,15).size==(1080,1920)
        assert answer_frame(design.background(),anchor).size==(1080,1920)
    for i in range(len(PAIRS)):
        day=dt.date(2026,12,29)-dt.timedelta(days=i)
        for hour in ((6,13,18) if i<10 else (6,)):
            q,slides,cap,meta,evidence=prepare_slot(bank,ledger,hour,day,ROOT)
            assert not q and len(slides)==6 and all(im.size==(1080,1350) for im in slides)
            assert meta["concept_id"] not in used
            assert meta["evidence"] and len(cap)<=2200
            used.add(meta["concept_id"])
            ledger["slots"][f"{day.isoformat()}-{hour:02d}"]={"status":"published","permalink":"https://www.instagram.com/p/preview-only/","permalink_verified":True,**meta}
            if hour==6:
                from daily_reel_publisher import paired_parent,eligible_facts
                key,_,question=paired_parent(ledger,day,bank)
                assert question in eligible_facts(ROOT,ledger,bank,key)
                assert question not in eligible_facts(ROOT,ledger,bank)
                remember_questions(ledger,[question],bank)
                ledger["slots"]["reel-"+day.isoformat()+"-07"]={"status":"published","questions":[question.id],"stems":[question.stem_hash]}
    assert len(ledger["used_ids"])==len(PAIRS) and len(used)==len(PAIRS)+20
    # New profile preview is independent of any old 06 parent.
    from schedule_profile import SCHEDULE_CUTOVER,THREE_REELS_CUTOVER,carousel_hours,reel_hours,reel_kind
    new=fresh_state()
    for h in (7,13):
        qs,slides,caption,meta,evidence=prepare_slot(bank,new,h,SCHEDULE_CUTOVER,ROOT)
        assert len(slides)==6 and all(im.size==(1080,1350) for im in slides) and len(caption)<=2200
        assert "paired_question_id" not in meta
        assert (not qs and meta["content_mode"]=="concept") if h==7 else (len(qs)==3 and meta["content_mode"] in ("image","practice"))
        if qs: remember_questions(new,qs,bank)
        new["slots"][f"{SCHEDULE_CUTOVER.isoformat()}-{h:02d}"]={"status":"published",**meta}
    assert carousel_hours(THREE_REELS_CUTOVER)==(10,)
    assert reel_hours(THREE_REELS_CUTOVER)==(6,16,20)
    assert [reel_kind(THREE_REELS_CUTOVER,h) for h in reel_hours(THREE_REELS_CUTOVER)]==["mcq_reel","clinical_mcq_reel","concept_reel"]
    assert sorted(carousel_hours(THREE_REELS_CUTOVER)+reel_hours(THREE_REELS_CUTOVER))==[6,10,16,20]
    qs,slides,caption,meta,evidence=prepare_slot(bank,fresh_state(),10,THREE_REELS_CUTOVER,ROOT)
    assert len(slides)==6 and meta["content_mode"]=="concept" and not qs
    for removed in (7,13):
        try:prepare_slot(bank,fresh_state(),removed,THREE_REELS_CUTOVER,ROOT)
        except ValueError:pass
        else:raise AssertionError("Removed carousel hour accepted")
    from concept_reel_preview import REEL_LESSONS,teaching_frame
    import reel_preview as design
    seen=set(used)
    for lesson in REEL_LESSONS:
        assert lesson["id"] not in seen and lesson["source"].startswith("https://")
        seen.add(lesson["id"])
        for page in range(5):
            assert teaching_frame(design.background(),lesson,page,phase=0.5).size==(1080,1920)
    assert len(REEL_LESSONS)==14
    print(f"Verified {len(used)} educational carousels and {len(ledger['used_ids'])} distinct morning pairs; no publication.")
if __name__=="__main__":main()
