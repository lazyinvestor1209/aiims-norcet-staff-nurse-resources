"""Daily Reel owner/schedule and write-ahead tests. Never post or use secrets."""
import copy
import datetime as dt
import json
import os
from pathlib import Path
import unittest
from unittest.mock import Mock,MagicMock,patch
from urllib.error import HTTPError

from publisher import fresh_state,remember_questions
from question_bank import load_bank
from fact_bank import load_facts
from daily_reel_event import (validate,Trigger,REPOSITORY,REPO_ID,OWNER_ID,OWNER_LOGIN,
                              ISSUE,WORKFLOW_REF,CRONS,LEGACY_CRONS,THREE_REEL_CRONS,FIRST_DAY,TZ)
import daily_reel_publisher as p

DAY=dt.date(2026,12,29)
NOW=dt.datetime(2026,12,29,14,30,tzinfo=dt.timezone.utc)
CREATED=NOW.isoformat().replace("+00:00","Z")
ENV={"GITHUB_EVENT_NAME":"schedule","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":REPOSITORY,
     "GITHUB_REPOSITORY_ID":str(REPO_ID),"GITHUB_REPOSITORY_OWNER_ID":str(OWNER_ID),
     "GITHUB_WORKFLOW_REF":WORKFLOW_REF,"GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":"98765"}
RECOVER_ENV={**ENV,"GITHUB_EVENT_NAME":"issue_comment"}
TRIGGER=Trigger(DAY,20,"schedule",None,"98765")

def repository():
    return {"full_name":REPOSITORY,"id":REPO_ID,"fork":False,"default_branch":"main","owner":{"id":OWNER_ID}}

def recovery():
    return {"action":"created","repository":repository(),"issue":{"number":ISSUE,"locked":True,"state":"open"},
            "sender":{"id":OWNER_ID,"login":OWNER_LOGIN},"comment":{"id":12345,"user":{"id":OWNER_ID,"login":OWNER_LOGIN},
             "author_association":"OWNER","body":"reel-recover "+DAY.isoformat()+" 20","created_at":CREATED,"updated_at":CREATED}}

class DailyGateTests(unittest.TestCase):
    def test_same_nominal_slot_for_schedule_and_recovery(self):
        n=validate({"schedule":"30 14 * * *"},NOW,ENV)
        r=validate(recovery(),NOW,RECOVER_ENV)
        self.assertEqual(n,TRIGGER)
        self.assertEqual(r.slot,n.slot)
        self.assertEqual(n.slot,"reel-2026-12-29-20")
        self.assertNotEqual(n.slot,"reel-test-2026-12-28")
    def test_no_today_or_out_of_window_or_wrong_cron(self):
        for now in (NOW-dt.timedelta(days=2),NOW-dt.timedelta(seconds=1),NOW+dt.timedelta(seconds=5401)):
            with self.assertRaises(ValueError):validate({"schedule":"30 14 * * *"},now,ENV)
        with self.assertRaises(ValueError):validate({"schedule":"45 14 * * *"},NOW,ENV)
        with self.assertRaises(ValueError):validate({"schedule":"30 14 * * *","repository":{**repository(),"fork":True}},NOW,ENV)
    def test_date_effective_slots_and_no_wrong_day_route(self):
        for day,crons in ((DAY,LEGACY_CRONS),(dt.date(2026,12,31),CRONS),(dt.date(2027,1,1),THREE_REEL_CRONS)):
            for cron,hour in crons.items():
                now=dt.datetime.combine(day,dt.time(hour,5),tzinfo=TZ)
                trigger=validate({"schedule":cron},now,ENV)
                self.assertEqual(trigger.hour,hour)
                self.assertEqual(trigger.slot,f"reel-{day.isoformat()}-{hour:02d}")
        with self.assertRaises(ValueError):validate({"schedule":"30 1 * * *"},dt.datetime(2026,12,31,7,5,tzinfo=TZ),ENV)
        with self.assertRaises(ValueError):validate({"schedule":"30 0 * * *"},dt.datetime(2026,12,30,6,5,tzinfo=TZ),ENV)
        with self.assertRaises(ValueError):validate({"schedule":"30 1 * * *"},NOW,ENV)
        with self.assertRaises(ValueError):
            validate({"schedule":"30 1 * * *"},dt.datetime.combine(DAY,dt.time(7,46),tzinfo=TZ),ENV)
    def test_delayed_historical_and_new_recovery_date_profile(self):
        after=dt.datetime(2027,1,1,10,0,tzinfo=TZ)
        for day,hour,valid in ((dt.date(2026,12,30),7,True),(dt.date(2026,12,30),6,False),
                              (dt.date(2026,12,30),18,False),(dt.date(2026,12,31),6,True),
                              (dt.date(2026,12,31),18,True),(dt.date(2026,12,31),7,False)):
            data=recovery();stamp=dt.datetime.combine(day,dt.time(hour,10),tzinfo=TZ).isoformat()
            data["comment"].update(body=f"reel-recover {day.isoformat()} {hour:02d}",created_at=stamp,updated_at=stamp)
            if valid:
                self.assertEqual(validate(data,after,RECOVER_ENV).slot,f"reel-{day.isoformat()}-{hour:02d}")
            else:
                with self.assertRaises(ValueError):validate(data,after,RECOVER_ENV)
    def test_three_reel_epoch_exact_types_and_delayed_recovery(self):
        from schedule_profile import THREE_REELS_CUTOVER,reel_kind
        old=THREE_REELS_CUTOVER-dt.timedelta(days=1)
        for day,hour,kind in ((old,18,"clinical_mcq_reel"),(old,20,"mcq_reel"),(old,22,"concept_reel"),
                              (THREE_REELS_CUTOVER,6,"mcq_reel"),(THREE_REELS_CUTOVER,16,"clinical_mcq_reel"),(THREE_REELS_CUTOVER,20,"concept_reel")):
            self.assertEqual(reel_kind(day,hour),kind)
            stamp=dt.datetime.combine(day,dt.time(hour,5),tzinfo=TZ)
            cron=f"30 {(hour-6)%24} * * *"
            data=recovery();data["comment"].update(body=f"reel-recover {day.isoformat()} {hour:02d}",created_at=stamp.isoformat(),updated_at=stamp.isoformat())
            self.assertEqual(validate({"schedule":cron},stamp,ENV).slot,f"reel-{day.isoformat()}-{hour:02d}")
            before_hold=dt.datetime(2027,1,1,23,59,tzinfo=TZ)
            self.assertEqual(validate(data,before_hold,RECOVER_ENV).slot,f"reel-{day.isoformat()}-{hour:02d}")
            with self.assertRaisesRegex(ValueError,"NURSING_NOMINAL_REEL_HELD"):
                validate(data,dt.datetime(2027,1,2,0,0,tzinfo=TZ),RECOVER_ENV)
        for day,hour in ((old,16),(THREE_REELS_CUTOVER,18),(THREE_REELS_CUTOVER,22)):
            stamp=dt.datetime.combine(day,dt.time(hour,5),tzinfo=TZ)
            data=recovery();data["comment"].update(body=f"reel-recover {day.isoformat()} {hour:02d}",created_at=stamp.isoformat(),updated_at=stamp.isoformat())
            with self.assertRaises(ValueError):validate({"schedule":f"30 {(hour-6)%24} * * *"},stamp,ENV)
            with self.assertRaises(ValueError):validate(data,stamp+dt.timedelta(days=2),RECOVER_ENV)
    def test_new_nominal_reels_held_before_network_from_jan2(self):
        for cron,hour in THREE_REEL_CRONS.items():
            stamp=dt.datetime(2027,1,2,hour,5,tzinfo=TZ)
            with self.assertRaisesRegex(ValueError,"NURSING_NOMINAL_REEL_HELD"):
                validate({"schedule":cron},stamp,ENV)
            data=recovery();data["comment"].update(body=f"reel-recover 2027-01-02 {hour:02d}",created_at=stamp.isoformat(),updated_at=stamp.isoformat())
            with self.assertRaisesRegex(ValueError,"NURSING_NOMINAL_REEL_HELD"):
                validate(data,stamp,RECOVER_ENV)
    def test_generic_manual_reels_held_on_actual_jan2_including_late_comment(self):
        env={**RECOVER_ENV,"GITHUB_ACTOR_ID":str(OWNER_ID)}
        for command in ("quiz","reel"):
            before=dt.datetime(2027,1,1,23,59,tzinfo=TZ)
            data=recovery();data["issue"]["number"]=800
            stamp=(before-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            data["comment"].update(body=command,created_at=stamp,updated_at=stamp)
            self.assertEqual(validate(data,before,env).mode,"manual")
            after=before+dt.timedelta(minutes=2)
            with self.assertRaisesRegex(ValueError,"NURSING_GENERIC_MANUAL_REEL_HELD"):
                validate(data,after,env,initial=False)
            fresh=after.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            data["comment"].update(created_at=fresh,updated_at=fresh)
            with self.assertRaisesRegex(ValueError,"NURSING_GENERIC_MANUAL_REEL_HELD"):
                validate(data,after,env)
    def test_wrong_runner_context_rejected(self):
        for key,val in (("GITHUB_EVENT_NAME","workflow_dispatch"),("GITHUB_EVENT_NAME","push"),
                        ("GITHUB_EVENT_NAME","pull_request"),("GITHUB_REF","refs/heads/other"),
                        ("GITHUB_REPOSITORY","other/repo"),("GITHUB_REPOSITORY_ID","1"),
                        ("GITHUB_REPOSITORY_OWNER_ID","2"),("GITHUB_WORKFLOW_REF","other"),
                        ("GITHUB_RUN_ATTEMPT","2"),("GITHUB_RUN_ID","invalid")):
            with self.subTest(key=key),self.assertRaises(ValueError):validate({"schedule":"30 14 * * *"},NOW,{**ENV,key:val})
    def test_recovery_owner_issue_date_and_time(self):
        for path,val in (("action","edited"),("repository.fork",True),("repository.id",1),
                         ("repository.default_branch","dev"),("issue.number",812),("issue.number",800),
                         ("issue.locked",False),("issue.state","closed"),("issue.pull_request",{}),
                         ("sender.id",1),("sender.login","other"),("comment.user.id",1),
                         ("comment.user.login","other"),("comment.author_association","MEMBER"),
                         ("comment.body","reel-recover 2026-12-27 20"),("comment.body","reel-recover 2026-12-30 20"),("comment.body","reel-recover 2026-12-29 20 "),
                         ("comment.updated_at","changed"),("comment.id",True)):
            data=recovery();x=data;parts=path.split(".")
            for k in parts[:-1]:x=x[k]
            x[parts[-1]]=val
            with self.subTest(path=path),self.assertRaises(ValueError):validate(data,NOW,RECOVER_ENV)
        self.assertEqual(validate(recovery(),NOW+dt.timedelta(days=2),RECOVER_ENV).slot,"reel-2026-12-29-20")
        with self.assertRaises(ValueError):validate(recovery(),NOW-dt.timedelta(seconds=1),RECOVER_ENV)

class FactGuardTests(unittest.TestCase):
    def test_fact_pool_exact_and_duplicate_guard(self):
        bank=load_facts(p.ROOT);q=next(x for x in bank if x.id=="fact:neuro-cns")
        state=fresh_state()
        self.assertIn(q,p.eligible_facts(p.ROOT,state,bank))
        for key,value in (("used_ids",q.id),("used_stems",q.stem_hash),("used_stem_texts",p.normalized_stem(q.stem))):
            data=fresh_state();data[key].append(value)
            with self.subTest(key=key):self.assertNotIn(q,p.eligible_facts(p.ROOT,data,bank))
        self.assertNotIn(q,p.eligible_facts(p.ROOT,fresh_state(),[]))
    def test_ten_daily_selections_use_fresh_canonical_facts(self):
        from daily_reel_preview import select_daily_question
        bank=load_bank(p.ROOT);state=fresh_state()
        selected_ids=set();selected_stems=set()
        for offset in range(10):
            day=FIRST_DAY+dt.timedelta(days=offset)
            q=select_daily_question(p.ROOT,state,day)
            self.assertIn(q,p.eligible_facts(p.ROOT,state,bank))
            self.assertEqual(q.difficulty,"Easy")
            self.assertNotIn(q.id,selected_ids);self.assertNotIn(q.stem_hash,selected_stems)
            selected_ids.add(q.id);selected_stems.add(q.stem_hash)
            remember_questions(state,[q],bank)
        self.assertEqual(len(selected_ids),10)

    def test_morning_pair_held_for_07_and_exact_parent_required(self):
        from paired_topics import PAIRS
        bank=load_facts(p.ROOT)
        cid=next(iter(PAIRS));qid=PAIRS[cid][0]
        q=next(x for x in bank if x.id==qid)
        state=fresh_state();key=DAY.isoformat()+"-06"
        self.assertNotIn(q,p.eligible_facts(p.ROOT,state,bank))
        with self.assertRaises(RuntimeError):p.paired_parent(state,DAY,bank)
        state["slots"][key]={"status":"published","permalink_verified":True,"permalink":"https://www.instagram.com/p/morning/",
                           "content_mode":"concept","concept_id":cid,"paired_question_id":q.id,
                           "paired_stem_hash":q.stem_hash,"paired_stem_text":q.stem}
        got,parent,paired=p.paired_parent(state,DAY,bank)
        self.assertEqual((got,paired),(key,q))
        state["slots"][key]["permalink"]="https://example.com/p/morning/"
        with self.assertRaises(RuntimeError):p.paired_parent(state,DAY,bank)
        state["slots"][key]["permalink"]="https://www.instagram.com/p/morning/"
        self.assertNotIn(q,p.eligible_facts(p.ROOT,state,bank))
        self.assertIn(q,p.eligible_facts(p.ROOT,state,bank,key))
        state["used_ids"].append(q.id)
        self.assertNotIn(q,p.eligible_facts(p.ROOT,state,bank,key))
        state["slots"][key]["paired_stem_hash"]="incorrect"
        with self.assertRaises(RuntimeError):p.paired_parent(state,DAY,bank)

    def test_medium_fact_and_morning_pair_explicitly_excluded(self):
        from daily_reel_preview import candidates,select_daily_question
        from education_schedule import _eligible_pair
        bank=load_facts(p.ROOT);medium=next(q for q in bank if q.id=="fact:resp-ventilation")
        self.assertEqual(medium.difficulty,"Medium")
        self.assertNotIn(medium,p.eligible_facts(p.ROOT,fresh_state(),bank))
        self.assertFalse(_eligible_pair(medium,fresh_state(),bank,p.near_duplicate,p.historical_stems))
        data=fresh_state()
        data["slots"][DAY.isoformat()+"-06"]={"status":"published","permalink_verified":True,
            "permalink":"https://www.instagram.com/p/morning/","content_mode":"concept",
            "concept_id":"concept-gas-exchange-v1","paired_question_id":medium.id,
            "paired_stem_hash":medium.stem_hash,"paired_stem_text":p.normalized_stem(medium.stem)}
        with self.assertRaisesRegex(RuntimeError,"paired source identity changed"):
            p.paired_parent(data,DAY,bank)
        with patch("daily_reel_preview.load_bank",return_value=[medium]):
            self.assertEqual(list(candidates(p.ROOT,fresh_state())),[])
            with self.assertRaisesRegex(RuntimeError,"No unused reviewed Easy fact"):
                select_daily_question(p.ROOT,fresh_state(),DAY)

    def test_top_practice_label_and_comment_prompt_in_approved_layout(self):
        from daily_reel_preview import question_frame,design,tx
        q=next(q for q in load_facts(p.ROOT) if q.id=="fact:neuro-cns")
        with patch("daily_reel_preview.tx",wraps=tx) as text_draw:
            image=question_frame(design.background(),q,15)
        self.assertEqual(image.size,(1080,1920))
        drawn=[c.args[2] for c in text_draw.call_args_list]
        self.assertIn("NORCET-STYLE PRACTICE • 15 SEC",drawn)
        self.assertIn("Comment A / B / C / D",drawn)
        self.assertNotIn("PREVIOUS YEAR QUESTION",drawn)

    def test_second_is_distinct_fresh_and_unanswered(self):
        from daily_reel_preview import (select_second_question,distinct_second,public_second_evidence,
            question_frame,design,tx,daily_caption,daily_promo,WARM_CTA)
        from dataclasses import replace
        bank=load_bank(p.ROOT);state=fresh_state()
        q=next(q for q in bank if q.id=="fact:neuro-cns")
        second=select_second_question(p.ROOT,state,DAY,q)
        self.assertTrue(distinct_second(q,second))
        self.assertIn(second,p.eligible_facts(p.ROOT,state,bank,allow_medium=True))
        self.assertFalse(distinct_second(q,q))
        self.assertFalse(distinct_second(replace(q,explanation=second.options["ABCD".index(second.letter)]),second))
        self.assertFalse(distinct_second(replace(q,tip=second.options["ABCD".index(second.letter)]),second))
        evidence=public_second_evidence(second)
        self.assertEqual(set(evidence),{"stem","stem_hash","options","subject","difficulty"})
        semantic=replace(second,id="fact:correct-answer-"+second.options["ABCD".index(second.letter)].lower())
        self.assertEqual(public_second_evidence(semantic),evidence)
        self.assertNotIn(semantic.id,json.dumps(public_second_evidence(semantic)))
        self.assertNotIn(second.explanation,daily_caption(q,second))
        self.assertNotIn(second.stem,daily_caption(q,second))
        self.assertIn(WARM_CTA,daily_caption(q,second))
        self.assertIn(q.explanation,daily_caption(q,second))
        self.assertIn(q.tip,daily_caption(q,second))
        self.assertIn("Other choices",daily_caption(q,second))
        self.assertNotIn(second.tip,daily_caption(q,second))
        with patch("daily_reel_preview.tx",wraps=tx) as draw:
            image=question_frame(design.background(),second,15,second=True)
        self.assertEqual(image.size,(1080,1920))
        words=[c.args[2] for c in draw.call_args_list]
        self.assertIn("YOUR TURN • QUESTION 2 • 15 SEC",words)
        self.assertIn("Your turn — comment A / B / C / D",words)
        self.assertFalse(any("CORRECT ANSWER" in str(x) for x in words))
        self.assertEqual(daily_promo(design.background(),DAY).size,(1080,1920))
        remember_questions(state,[q,second],bank)
        self.assertNotIn(second,p.eligible_facts(p.ROOT,state,bank,allow_medium=True))

    def test_second_missing_or_forged_answer_metadata_rejected(self):
        from daily_reel_preview import evidence_for,daily_caption,select_second_question
        import tempfile
        bank=load_bank(p.ROOT);state=fresh_state()
        q=next(q for q in bank if q.id=="fact:neuro-cns")
        second=select_second_question(p.ROOT,state,DAY,q)
        valid=evidence_for(p.ROOT,q,second)
        self.assertEqual((valid["question_seconds"],valid["answer_seconds"],valid["second_question_seconds"],valid["promo_seconds"],valid["duration_seconds"]),(15,15,15,8,53))
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td);(folder/"caption.txt").write_text(daily_caption(q,second))
            for bad in ({**valid,"second_question":{**valid["second_question"],"letter":second.letter}},
                        {**valid,"second_question":{**valid["second_question"],"id":second.id}},
                        {**valid,"second_question":None},
                        {**valid,"second_answer_revealed":True}):
                (folder/"evidence.json").write_text(json.dumps(bad))
                with patch.object(p,"verify_daily_assets") as media:
                    with self.assertRaisesRegex(RuntimeError,"Daily Reel evidence"):
                        p.verify_daily_preview(p.ROOT,folder,state,bank,day=DAY)
                    media.assert_not_called()
            (folder/"evidence.json").write_text(json.dumps(valid))
            with patch.object(p,"verify_daily_assets",return_value={}),patch.object(p,"verify_mcq_frames") as frames:
                result=p.verify_daily_preview(p.ROOT,folder,state,bank,expected_id=q.id,expected_second_id=second.id,day=DAY)
                self.assertEqual(result[0],[q,second])
                frames.assert_called_once()

    def test_concept_reel_rejects_previously_used_teaching_id(self):
        from concept_reel_preview import REEL_LESSONS
        lesson=REEL_LESSONS[0];state=fresh_state()
        state["slots"]["old"]={"concept_id":lesson["id"]}
        with self.assertRaisesRegex(RuntimeError,"already reserved"):
            p.verify_concept_preview(Path("preview"),state,lesson,REEL_LESSONS)

    def test_preview_rejects_old_timing_or_wrong_source_before_media(self):
        q=next(x for x in load_facts(p.ROOT) if x.id=="fact:neuro-cns")
        from daily_reel_preview import evidence_for,distinct_second
        second=next(x for x in load_facts(p.ROOT) if x.id=="fact:body-unit" and distinct_second(q,x))
        e=evidence_for(p.ROOT,q,second)
        for wrong in ({"answer_reveal_seconds":12},{"duration_seconds":24},{"source_blob":"wrong"},
                      {"letter":"wrong"},{"id":"not-reviewed"},{"audio":"old rain bed"},
                      {"difficulty":"Medium"},{"label":"Previous Year Question"}):
            with patch.object(p,"eligible_facts",return_value=[q,second]),patch.object(Path,"read_text",return_value=json.dumps({**e,**wrong})),patch.object(p,"verify_daily_assets") as verify:
                with self.subTest(wrong=wrong),self.assertRaisesRegex(RuntimeError,"Daily Reel evidence"):
                    p.verify_daily_preview(p.ROOT,Path("preview"),fresh_state(),[])
                verify.assert_not_called()

class StateStub:
    def __init__(self):
        self.data=fresh_state()
        self.data["test_slot"]="2026-12-28-06"
        self.data["slots"]["2026-12-28-06"]={"status":"published","test_verified":True,"media_id":"18137035277488796","permalink":"https://www.instagram.com/p/DheOYyilVXD/"}
        self.data["slots"][p.PRIOR_TEST]={"status":"published","content_mode":"reel_test","media_id":"18016450535991065","permalink_verified":True,"permalink":"https://www.instagram.com/reel/DhfNaRhutLU/"}
        self.saved=[]
    def save(self,msg):self.saved.append(copy.deepcopy(self.data))
    def close(self):pass

class DailyPublisherTests(unittest.TestCase):
    def setUp(self):
        self.state=StateStub();self.old=copy.deepcopy(self.state.data["slots"])
        self.q=next(x for x in load_facts(p.ROOT) if x.id=="fact:neuro-cns")
        from daily_reel_preview import distinct_second
        self.q2=next(x for x in load_facts(p.ROOT) if x.id=="fact:body-unit" and distinct_second(self.q,x))
        self.meta=Mock();self.meta.verify.return_value="9";self.meta.publish.return_value="123"
        self.host=Mock();self.host.ref="refs/heads/sarkaripe-social-media/"+TRIGGER.slot
        self.host.commit="a"*40;self.host.urls.return_value={"reel.mp4":"https://example.invalid/reel.mp4","cover.jpg":"https://example.invalid/cover.jpg"}
        mocks={"require_trigger":Mock(return_value=TRIGGER),"check_checkout":Mock(),"State":Mock(return_value=self.state),
               "load_bank":Mock(return_value=[self.q,self.q2]),"eligible_facts":Mock(return_value=[self.q,self.q2]),
               "verify_daily_preview":Mock(return_value=([self.q,self.q2],"caption",{"reel.mp4":"aa","cover.jpg":"bb"},10)),
               "source_blob":Mock(return_value="pin"),"connected_meta":Mock(return_value=self.meta),
               "TemporaryDailyReelMedia":Mock(return_value=self.host),"verify_public_media":Mock(),
               "build_reel":Mock(return_value="456"),"verified_reel_permalink":Mock(return_value="https://www.instagram.com/reel/abc/")}
        for key,val in mocks.items():
            patcher=patch.object(p,key,val);patcher.start();self.addCleanup(patcher.stop)
        temp=MagicMock();temp.return_value.__enter__.return_value="/synthetic/preview"
        patcher=patch.object(p.tempfile,"TemporaryDirectory",temp);patcher.start();self.addCleanup(patcher.stop)
        patcher=patch("daily_reel_preview.select_daily_question",return_value=self.q);self.select=patcher.start();self.addCleanup(patcher.stop)
        patcher=patch("daily_reel_preview.select_second_question",return_value=self.q2);self.select_second=patcher.start();self.addCleanup(patcher.stop)
        patcher=patch("daily_reel_preview.render_daily_reel");self.render=patcher.start();self.addCleanup(patcher.stop)
        patcher=patch.dict(os.environ,{"IG_PUBLISH_ENABLED":"true","IG_REEL_PUBLISH_ENABLED":"true"});patcher.start();self.addCleanup(patcher.stop)
    def test_manual_edit_after_intent_leaves_ambiguous_record_and_never_publish(self):
        trigger=Trigger(DAY,20,"manual",12345,"98766","reel-2026-12-29-manual-nursing-12345","quiz")
        p.require_trigger.side_effect=[trigger,trigger,trigger,ValueError("edited")]
        with self.assertRaisesRegex(ValueError,"edited"):
            p.publish_daily(p.ROOT)
        self.assertEqual("publishing",self.state.data["slots"][trigger.slot]["status"])
        self.meta.publish.assert_not_called()
        self.assertTrue(p.unresolved_publication(self.state.data))

    def test_account_configuration_and_identity_fail_before_render(self):
        from publisher import connected_meta
        p.connected_meta.side_effect=connected_meta
        with patch.dict(os.environ,{"IG_USER_ID":"","IG_ACCESS_TOKEN":"synthetic-token"}),patch("publisher.request.build_opener") as network:
            with self.assertRaisesRegex(RuntimeError,"IG_USER_ID"):
                p.publish_daily(p.ROOT)
            network.assert_not_called();p.check_checkout.assert_not_called();p.State.assert_not_called()
        p.connected_meta.side_effect=None
        self.meta.verify.side_effect=RuntimeError("Token is not for expected account")
        with self.assertRaisesRegex(RuntimeError,"Token is not for"):
            p.publish_daily(p.ROOT)
        p.load_bank.assert_not_called();self.render.assert_not_called()
        self.meta.publish.assert_not_called();p.TemporaryDailyReelMedia.assert_not_called()
        self.assertEqual(self.state.saved,[])
    def test_preflight_and_quota_rechecks_before_reservation_and_intent(self):
        def rendering(*args,**kwargs):
            self.assertEqual(self.meta.verify.call_count,1)
            self.assertEqual(self.meta.verify_quota.call_count,1)
            self.assertEqual(self.state.saved,[])
        self.render.side_effect=rendering
        p.publish_daily(p.ROOT)
        self.assertEqual(self.meta.verify.call_count,3)
        self.assertEqual(self.meta.verify_quota.call_count,3)
        self.meta.publish.assert_called_once()
    def test_account_change_before_reservation_does_not_host_or_publish(self):
        self.meta.verify.side_effect=["9","8"]
        with self.assertRaisesRegex(RuntimeError,"account changed"):
            p.publish_daily(p.ROOT)
        self.render.assert_called_once();p.TemporaryDailyReelMedia.assert_not_called()
        self.meta.publish.assert_not_called();self.assertEqual(self.state.saved,[])
    def test_lost_quota_before_intent_preserves_failure_no_publish(self):
        self.meta.verify_quota.side_effect=[None,None,RuntimeError("quota unavailable")]
        with self.assertRaisesRegex(RuntimeError,"quota unavailable"):
            p.publish_daily(p.ROOT)
        self.assertEqual(self.state.data["slots"][TRIGGER.slot]["status"],"failed_before_publish")
        self.meta.publish.assert_not_called()
        self.host.remove_confirmed.assert_not_called()
    def test_shared_durable_intent_one_publish_no_change_to_old_slots(self):
        def post(user,container):
            durable=self.state.saved[-1]
            self.assertEqual(durable["slots"][TRIGGER.slot]["status"],"publishing")
            self.assertIn(self.q.id,durable["used_ids"])
            self.assertIn(self.q2.id,durable["used_ids"])
            self.assertEqual(durable["slots"][TRIGGER.slot]["questions"],[self.q.id,self.q2.id])
            self.assertEqual((user,container),("9","456"));return "123"
        self.meta.publish.side_effect=post
        p.publish_daily(p.ROOT)
        self.assertTrue(self.state.data["slots"][TRIGGER.slot]["permalink_verified"])
        for key,value in self.old.items():self.assertEqual(self.state.data["slots"][key],value)
        self.assertEqual(self.state.data["test_slot"],"2026-12-28-06")
        self.host.remove_confirmed.assert_called_once()
        # Recovery and native use the same daily slot.
        p.require_trigger.return_value=Trigger(DAY,20,"recover",12345,"98766")
        p.publish_daily(p.ROOT)
        self.meta.publish.assert_called_once();self.render.assert_called_once()
    def assert_quota_fallback_publishes_same_question(self,trigger,q):
        from gemini_mcq import Gemini
        api=Gemini("fixture")
        errors=[HTTPError("https://example.invalid",429,"RESOURCE_EXHAUSTED",{},None) for _ in range(2)]
        with patch.dict(os.environ,{"IG_GEMINI_ENABLED":"true","GEMINI_API_KEY":"fixture"}),patch("gemini_mcq.Gemini",return_value=api),patch.object(api.opener,"open",side_effect=errors) as op:
            p.publish_daily(p.ROOT)
            entry=self.state.data["slots"][trigger.slot]
            self.assertTrue(entry["permalink_verified"])
            self.assertEqual(entry["questions"],[q.id,self.q2.id])
            self.assertEqual(entry["stems"],[q.stem_hash,self.q2.stem_hash])
            self.assertEqual(entry["question_generation"],{"origin":"verified-bank","reason":"Gemini HTTP 429"})
            self.assertEqual(self.render.call_args.kwargs["question"],q)
            self.assertEqual(self.render.call_args.kwargs["second"],self.q2)
            self.assertIsNone(self.render.call_args.kwargs["draft"])
            self.assertIn(q.id,self.state.data["used_ids"])
            self.assertIn(self.q2.id,self.state.data["used_ids"])
            self.assertIn(q.stem_hash,self.state.data["used_stems"])
            self.assertEqual(op.call_count,2)
            p.require_trigger.return_value=Trigger(trigger.day,trigger.hour,"recover",12345,"98766")
            p.publish_daily(p.ROOT)
            self.assertEqual(op.call_count,2)
            self.meta.publish.assert_called_once()
            self.render.assert_called_once()

    def test_20_quota_failure_falls_back_and_publishes_once(self):
        self.assert_quota_fallback_publishes_same_question(TRIGGER,self.q)

    def test_07_quota_failure_preserves_verified_morning_pair_and_publishes_once(self):
        paired=next(q for q in load_facts(p.ROOT) if q.id=="fact:resp-alveoli")
        parent_key=DAY.isoformat()+"-06"
        parent={"status":"published","media_id":"999","permalink_verified":True,"permalink":"https://www.instagram.com/p/morning/",
                "content_mode":"concept","concept_id":"concept-gas-exchange-v1",
                "paired_question_id":paired.id,"paired_stem_hash":paired.stem_hash,
                "paired_stem_text":p.normalized_stem(paired.stem)}
        self.state.data["slots"][parent_key]=copy.deepcopy(parent)
        trigger=Trigger(DAY,7,"schedule",None,"98765")
        p.require_trigger.return_value=trigger
        p.load_bank.return_value=[paired,self.q2]
        p.eligible_facts.return_value=[paired,self.q2]
        p.verify_daily_preview.return_value=([paired,self.q2],"caption",{"reel.mp4":"aa","cover.jpg":"bb"},10)
        self.assert_quota_fallback_publishes_same_question(trigger,paired)
        self.assertEqual(self.state.data["slots"][parent_key],parent)
        self.assertEqual(self.state.data["slots"][trigger.slot]["parent_slot"],parent_key)
        self.select.assert_not_called()

    def test_pause_and_missing_bootstrap_or_ambiguous_past_slot(self):
        with patch.dict(os.environ,{"IG_REEL_PUBLISH_ENABLED":"false"}):p.publish_daily(p.ROOT)
        self.render.assert_not_called()
        self.state.data["slots"][p.PRIOR_TEST]["permalink_verified"]=False
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.state.data["slots"][p.PRIOR_TEST]["permalink_verified"]=True
        self.state.data["slots"]["2026-12-28-18"]={"status":"published","media_id":"1","permalink_verified":False}
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.state.data["slots"]["2026-12-28-18"]={"status":"publishing"}
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.render.assert_not_called();self.meta.publish.assert_not_called()
    def test_no_candidates_or_renderer_mismatch_never_publish(self):
        p.eligible_facts.return_value=[]
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.render.assert_not_called()
        p.eligible_facts.return_value=[self.q,self.q2]
        self.select.return_value=Mock(id="unknown",difficulty="Easy")
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.render.assert_not_called();self.meta.publish.assert_not_called()
    def test_known_failure_occupied_no_retry(self):
        p.build_reel.side_effect=RuntimeError("pre-intent failure")
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.assertEqual(self.state.data["slots"][TRIGGER.slot]["status"],"failed_before_publish")
        self.assertIn(self.q.id,self.state.data["used_ids"])
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.meta.publish.assert_not_called()
    def test_publish_uncertain_never_relabel_or_retry(self):
        self.meta.publish.side_effect=RuntimeError("API outcome uncertain")
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.assertEqual(self.state.data["slots"][TRIGGER.slot]["status"],"publishing")
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.meta.publish.assert_called_once();self.host.remove_confirmed.assert_not_called()
    def test_unverified_permalink_retained_blocks_next_day(self):
        p.verified_reel_permalink.side_effect=RuntimeError("readback unavailable")
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.assertEqual(self.state.data["slots"][TRIGGER.slot]["status"],"published")
        self.assertFalse(self.state.data["slots"][TRIGGER.slot]["permalink_verified"])
        self.host.remove_confirmed.assert_not_called()
        p.require_trigger.return_value=Trigger(DAY+dt.timedelta(days=1),20,"schedule",None,"999")
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.meta.publish.assert_called_once()
    def test_expiry_before_intent_never_publish(self):
        p.require_trigger.side_effect=[TRIGGER,TRIGGER,ValueError("expired")]
        with self.assertRaises(ValueError):p.publish_daily(p.ROOT)
        self.assertEqual(self.state.data["slots"][TRIGGER.slot]["status"],"failed_before_publish")
        self.meta.publish.assert_not_called()
    def test_uncertain_intent_save_not_known_failed(self):
        real=self.state.save
        def fail_intent(msg):
            if msg.startswith("Record daily Reel publish intent"):raise RuntimeError("uncertain state write")
            real(msg)
        self.state.save=fail_intent
        with self.assertRaises(RuntimeError):p.publish_daily(p.ROOT)
        self.assertEqual(self.state.data["slots"][TRIGGER.slot]["status"],"publishing")
        self.assertNotIn("failed_before_publish",[x["slots"][TRIGGER.slot]["status"] for x in self.state.saved])
        self.meta.publish.assert_not_called()

class HeldProgramTests(unittest.TestCase):
    def test_future_19_route_preserves_old_slots(self):
        from schedule_profile import program,reel_hours,reel_kind,nominal_aliases
        day=dt.date(2027,1,5)
        self.assertIsNone(program.CUTOVER)
        self.assertEqual(reel_hours(day),(6,16,20))
        with patch.object(program,"CUTOVER",day):
            self.assertEqual(reel_hours(day),(6,16,19))
            self.assertEqual([reel_kind(day,h) for h in (6,16,19)],["clinical_mcq_reel","concept_reel","mcq_reel"])
            # Actual interim hold remains mandatory even if schedule is edited.
            with self.assertRaisesRegex(ValueError,"NURSING_NOMINAL_REEL_HELD"):
                validate({"schedule":"30 13 * * *"},dt.datetime.combine(day,dt.time(19,5),tzinfo=TZ),ENV)
            # Exercise prospective route only in a test-only mock of the later coordinated hold retirement.
            with patch("daily_reel_event.LEGACY_NOMINAL_REELS_HELD_FROM",dt.date.max):
                self.assertEqual(validate({"schedule":"30 13 * * *"},dt.datetime.combine(day,dt.time(19,5),tzinfo=TZ),ENV).slot,"reel-2027-01-05-19")
            self.assertEqual(nominal_aliases("reel-2027-01-05-19"),("reel-2027-01-05-19","2027-01-05-19"))
            self.assertEqual(reel_hours(day-dt.timedelta(days=1)),(6,16,20))
            with self.assertRaisesRegex(ValueError,"Unexpected daily Reel cron"):
                validate({"schedule":"30 14 * * *"},dt.datetime.combine(day,dt.time(20,5),tzinfo=TZ),ENV)

if __name__=="__main__":unittest.main()
