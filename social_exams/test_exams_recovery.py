import copy
import datetime as dt
import os
import unittest
from unittest.mock import Mock, patch
import exams_recovery_event as r
import publish as p

def at(hour,minute=0):return dt.datetime(2026,12,29,hour,minute,tzinfo=r.TZ)

def fixture(body,created):
    user={"id":r.OWNER_ID,"login":r.OWNER_LOGIN}
    stamp=created.astimezone(dt.timezone.utc).isoformat()
    payload={"action":"created","repository":{"id":r.REPOSITORY_ID,"full_name":r.REPOSITORY,"default_branch":"main","owner":{"id":r.OWNER_ID}},"issue":{"number":r.ISSUE,"locked":True,"state":"open"},"sender":user.copy(),"comment":{"id":17,"user":user.copy(),"author_association":"OWNER","body":body,"created_at":stamp,"updated_at":stamp}}
    env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":r.REPOSITORY,"GITHUB_REPOSITORY_ID":str(r.REPOSITORY_ID),"GITHUB_RUN_ATTEMPT":"1"}
    return payload,env

class ExamsRecoveryTests(unittest.TestCase):
    def test_exact_nominal_keys_native_parity(self):
        for hour in r.HOURS:
            now=at(hour,10);body=f"exams-recover 2026-12-29 {hour:02d}"
            payload,env=fixture(body,at(hour,5))
            mode,slot,h=r.validate(payload,now,env)
            cron=next(k for k,v in p.CRONS.items() if v==hour)
            self.assertEqual((mode,slot,h),("recover",*p.slot_for(now,cron)))

    def test_cutover_recovery_rejects_unapproved_historical_evening_slots(self):
        for hour in (20,22):
            old=at(hour,10)+dt.timedelta(days=1)
            payload,env=fixture(f"exams-recover 2026-12-30 {hour:02d}",old)
            with self.assertRaises(ValueError):r.validate(payload,old,env)
            new=old+dt.timedelta(days=1)
            payload,env=fixture(f"exams-recover 2026-12-31 {hour:02d}",new)
            cron=next(k for k,v in p.CRONS.items() if v==hour)
            self.assertEqual(r.validate(payload,new,env),("recover",*p.slot_for(new,cron)))
        old=at(10,10)
        payload,env=fixture("exams-recover 2026-12-29 10",old)
        self.assertEqual(r.validate(payload,old+dt.timedelta(days=3),env),("recover","2026-12-29-1000",10))
        with self.assertRaisesRegex(ValueError,"EXAMS_NOMINAL_REEL_HELD"):
            r.validate(payload,old+dt.timedelta(days=4),env)

    def test_latest_16_20_slots_and_historical_14_18_22(self):
        after=dt.datetime(2027,1,2,23,0,tzinfo=r.TZ)
        for day in (dt.date(2026,12,31),dt.date(2027,1,1)):
            for hour in (6,10,14,16,18,20,22):
                stamp=dt.datetime.combine(day,dt.time(hour,5),tzinfo=r.TZ)
                payload,env=fixture(f"exams-recover {day.isoformat()} {hour:02d}",stamp)
                if hour in ({6,10,14,18,20,22} if day==dt.date(2026,12,31) else {6,10,16,20}):
                    before=dt.datetime(2027,1,1,23,59,tzinfo=r.TZ)
                    self.assertEqual(r.validate(payload,before,env),("recover",f"{day.isoformat()}-{hour:02d}00",hour))
                    if p.slots_for(day)[hour]=="carousel":
                        self.assertEqual(r.validate(payload,after,env),("recover",f"{day.isoformat()}-{hour:02d}00",hour))
                    else:
                        with self.assertRaisesRegex(ValueError,"EXAMS_NOMINAL_REEL_HELD"):
                            r.validate(payload,after,env)
                    cron=next(k for k,v in p.CRONS.items() if v==hour)
                    self.assertEqual(p.slot_for(stamp,cron),(f"{day.isoformat()}-{hour:02d}00",hour))
                else:
                    with self.assertRaises(ValueError):r.validate(payload,after,env)
    def test_owner_only_new_locked_issue_context(self):
        payload,env=fixture("exams-recover 2026-12-29 10",at(10,5))
        for path,value in [(("issue","number"),800),(("issue","locked"),False),(("issue","state"),"closed"),(("issue","pull_request"),{}),(("sender","id"),123),(("sender","login"),"other"),(("comment","user","id"),123),(("comment","author_association"),"MEMBER"),(("comment","updated_at"),"2026-12-29T00:00:00Z"),(("repository","id"),123),(("repository","default_branch"),"dev"),(("action",),"edited")]:
            bad=copy.deepcopy(payload);node=bad
            for key in path[:-1]:node=node[key]
            node[path[-1]]=value
            with self.subTest(path=path),self.assertRaises(ValueError):r.validate(bad,at(10,10),env)
        for key,value in [("GITHUB_RUN_ATTEMPT","2"),("GITHUB_REF","refs/heads/other"),("GITHUB_EVENT_NAME","workflow_dispatch"),("GITHUB_REPOSITORY_ID","999")]:
            with self.subTest(key=key),self.assertRaises(ValueError):r.validate(payload,at(10,10),dict(env,**{key:value}))

    def test_delayed_recovery_and_nominal_key(self):
        for body,created,now in [("exams-recover 2026-12-29 10",at(9,59),at(10,0)),("exams-recover 2026-12-29 13",at(13),at(13)),("exams-recover 2026-12-27 10",at(10),at(10)),("exams-recover 2026-12-29 10\n",at(10),at(10)),("exams-recover 2026-12-30 10",at(10),at(10)+dt.timedelta(days=1))]:
            payload,env=fixture(body,created)
            with self.subTest(body=body,now=now),self.assertRaises(ValueError):r.validate(payload,now,env)
        payload,env=fixture("exams-recover 2026-12-29 10",at(10,1))
        for now in (at(10,25),at(12),at(10)+dt.timedelta(days=3)):
            self.assertEqual(r.validate(payload,now,env),("recover","2026-12-29-1000",10))
        payload,env=fixture("exams-recover 2026-12-28 10",at(10))
        self.assertEqual(r.validate(payload,at(10),env,initial=False),("recover","2026-12-28-1000",10))

    def test_future_recovery_carousel_remains_available_and_reels_hold(self):
        for hour in (6,10,16,20):
            stamp=dt.datetime(2027,1,2,hour,5,tzinfo=r.TZ)
            payload,env=fixture(f"exams-recover 2027-01-02 {hour:02d}",stamp)
            if hour==10:
                self.assertEqual(r.validate(payload,stamp,env),("recover","2027-01-02-1000",10))
            else:
                with self.assertRaisesRegex(ValueError,"EXAMS_NOMINAL_REEL_HELD"):
                    r.validate(payload,stamp,env)
    def test_fixed_one_time_extra(self):
        payload,env=fixture("exams-publish-now 2026-12-29",at(7,25))
        self.assertEqual(r.validate(payload,at(7,26),env),("extra","2026-12-29-extra",6))
        for body,stamp,now in [("exams-publish-now 2026-12-29",at(7,24),at(7,25)),("exams-publish-now 2026-12-29",at(9,29),at(9,31)),("exams-publish-now 2026-12-30",at(8),at(8)),("exams-publish-now 2026-12-29",at(8)+dt.timedelta(days=1),at(8)+dt.timedelta(days=1))]:
            payload,env=fixture(body,stamp)
            with self.assertRaises(ValueError):r.validate(payload,now,env)

    def test_repeated_extra_and_recovered_nominal_skip_before_meta(self):
        for slot,hour in [("2026-12-29-extra",6),("2026-12-29-0600",6),("2026-12-29-1000",10)]:
            data=p.fresh();data["slots"][slot]={"status":"published"}
            state=Mock(data=data)
            with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta") as meta,patch.object(p.tempfile,"TemporaryDirectory",return_value=Mock()):
                p.live(authorize_fn=lambda now:(slot,hour),trigger="owner_recovery")
                meta.assert_not_called();state.save.assert_not_called()
        data=p.fresh();data["slots"]["2026-12-29-0630"]={"status":"published"}
        state=Mock(data=data)
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta") as meta,patch.object(p.tempfile,"TemporaryDirectory",return_value=Mock()):
            p.live(authorize_fn=lambda now:("2026-12-29-0600",6),trigger="owner_recovery")
            meta.assert_not_called();state.save.assert_not_called()

    def test_owner_publisher_requires_opt_in_and_dedicated(self):
        with patch.object(p,"main_context"),patch.object(p,"event_mode",return_value=("extra","2026-12-29-extra",6)) as event:
            with patch.dict(os.environ,{},clear=True),self.assertRaises(RuntimeError):p.authorize_owner(at(8))
            with patch.dict(os.environ,{"EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"shared"},clear=True),self.assertRaises(RuntimeError):p.authorize_owner(at(8))
            event.assert_not_called()
            with patch.dict(os.environ,{"EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"dedicated"},clear=True):self.assertEqual(p.authorize_owner(at(8)),("2026-12-29-extra",6))
            event.assert_called_once_with(at(8),initial=False,check_live=True)

if __name__=="__main__":unittest.main()
