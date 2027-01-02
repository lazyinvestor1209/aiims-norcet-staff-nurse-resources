import copy
import datetime as dt
import unittest
from recovery_event import validate, TZ

class TestRecoveryEvent(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2026,12,28,13,10,tzinfo=TZ)
        self.env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main",
                  "GITHUB_REPOSITORY":"lazyinvestor1209/test-ai-platform","GITHUB_REPOSITORY_ID":"1471139370","GITHUB_RUN_ATTEMPT":"1"}
        owner={"id":360935507,"login":"lazyinvestor1209"}
        self.payload={"action":"created","repository":{"full_name":self.env["GITHUB_REPOSITORY"],"id":1471139370,"default_branch":"main","owner":owner.copy()},
          "issue":{"number":800,"locked":True,"state":"open"},"sender":owner.copy(),
          "comment":{"id":42,"user":owner.copy(),"author_association":"OWNER","body":"probe 2026-12-28 13",
                     "created_at":"2026-12-28T07:39:00Z","updated_at":"2026-12-28T07:39:00Z"}}
    def test_date_effective_recovery_and_old_delayed_command(self):
        after=dt.datetime(2027,1,1,10,0,tzinfo=TZ)
        for day,hour,valid in ((dt.date(2026,12,30),6,True),(dt.date(2026,12,30),18,True),
                              (dt.date(2026,12,30),7,False),(dt.date(2026,12,31),7,True),
                              (dt.date(2026,12,31),13,True),(dt.date(2026,12,31),6,False),
                              (dt.date(2026,12,31),18,False)):
            data=copy.deepcopy(self.payload)
            stamp=dt.datetime.combine(day,dt.time(hour,10),tzinfo=TZ).isoformat()
            data["comment"].update(body=f"recover {day.isoformat()} {hour:02d}",created_at=stamp,updated_at=stamp)
            if valid:
                self.assertEqual(validate(data,after,self.env),("recover",day.isoformat(),hour))
            else:
                with self.assertRaises(ValueError):validate(data,after,self.env)
    def test_probe_and_recover(self):
        self.assertEqual(validate(self.payload,self.now,self.env),("probe","2026-12-28",13))
        self.payload["comment"]["body"]="recover 2026-12-28 13"
        self.assertEqual(validate(self.payload,self.now,self.env),("recover","2026-12-28",13))
    def test_all_slots_on_future_calendar_date(self):
        for hour in (7,10,13):
            with self.subTest(hour=hour):
                now=dt.datetime(2027,1,2,hour,10,tzinfo=TZ)
                candidate=copy.deepcopy(self.payload)
                candidate["comment"]["body"]=f"recover 2027-01-02 {hour:02d}"
                stamp=(now-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).isoformat()
                candidate["comment"]["created_at"]=candidate["comment"]["updated_at"]=stamp
                if hour==10:
                    self.assertEqual(validate(candidate,now,self.env),("recover","2027-01-02",hour))
                else:
                    with self.assertRaises(ValueError):validate(candidate,now,self.env)
    def test_latest_concept_recovery_uses_original_key_and_old_slots_stay_valid(self):
        after=dt.datetime(2027,1,2,12,0,tzinfo=TZ)
        for day,hour,valid in ((dt.date(2026,12,31),7,True),(dt.date(2026,12,31),13,True),(dt.date(2026,12,31),10,False),
                              (dt.date(2027,1,1),7,False),(dt.date(2027,1,1),13,False),(dt.date(2027,1,1),10,True)):
            stamp=dt.datetime.combine(day,dt.time(hour,5),tzinfo=TZ).isoformat()
            data=copy.deepcopy(self.payload);data["comment"].update(body=f"recover {day.isoformat()} {hour:02d}",created_at=stamp,updated_at=stamp)
            if valid:
                self.assertEqual(validate(data,after,self.env),("recover",day.isoformat(),hour))
            else:
                with self.assertRaises(ValueError):validate(data,after,self.env)
    def test_morning_recovery_never_expires_and_retains_nominal_day(self):
        now=dt.datetime(2026,12,29,6,46,tzinfo=TZ)
        data=copy.deepcopy(self.payload);data["comment"]["body"]="recover 2026-12-29 06"
        stamp=(now-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).isoformat()
        data["comment"]["created_at"]=data["comment"]["updated_at"]=stamp
        self.assertEqual(validate(data,now,self.env),("recover","2026-12-29",6))
        self.assertEqual(validate(data,now+dt.timedelta(days=2),self.env),("recover","2026-12-29",6))
    def test_reject_malformed_and_untrusted_events(self):
        for path,key,value in [
            ((),"action","edited"), (("repository",),"full_name","untrusted/repo"), (("repository",),"id",123),
            (("repository",),"default_branch","other"), (("repository","owner"),"id",1),
            (("issue",),"number",72), (("issue",),"locked",False), (("issue",),"state","closed"),
            (("issue",),"pull_request",{}), (("sender",),"id",1), (("comment","user"),"id",1),
            (("sender",),"login","other"), (("comment",),"author_association","COLLABORATOR"),
            (("comment",),"body","recover 2026-12-28 10; echo unsafe"), (("comment",),"body","recover 2026-12-28 14"), (("comment",),"body","recover 2026-12-28 10"),
            (("comment",),"body","recover 2026-12-29 10"), (("comment",),"body","recover 2026-02-30 10"),
            (("comment",),"body","recover 2026-12-28 10\n"),
            (("comment",),"updated_at","2026-12-28T05:40:00Z"), (("comment",),"id",0),
        ]:
            candidate=copy.deepcopy(self.payload)
            node=candidate
            for name in path: node=node[name]
            node[key]=value
            with self.subTest(path=path,key=key), self.assertRaises(ValueError):
                validate(candidate,self.now,self.env)
    def test_reject_context_stale_and_wrong_date(self):
        for key,value in [("GITHUB_EVENT_NAME","push"),("GITHUB_REF","refs/heads/stale"),("GITHUB_REPOSITORY","other/r"),("GITHUB_REPOSITORY_ID","1"),("GITHUB_RUN_ATTEMPT","2")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(self.payload,self.now,dict(self.env,**{key:value}))
        for now in [dt.datetime(2026,12,28,13,22,tzinfo=TZ),dt.datetime(2026,12,28,14,31,tzinfo=TZ),dt.datetime(2026,12,29,13,10,tzinfo=TZ),dt.datetime(2026,12,28,13,8,tzinfo=TZ)]:
            with self.assertRaises(ValueError):
                validate(self.payload,now,self.env)

    def manual_payload(self, now):
        data=copy.deepcopy(self.payload)
        data["comment"]["body"]="manual-carousel 2026-12-29"
        stamp=(now-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).isoformat()
        data["comment"]["created_at"]=data["comment"]["updated_at"]=stamp
        return data

    def test_one_time_manual_windows(self):
        for hour,minute in [(7,25),(8,0),(9,30)]:
            now=dt.datetime(2026,12,29,hour,minute,tzinfo=TZ)
            self.assertEqual(validate(self.manual_payload(now),now,self.env),("manual_once","2026-12-29",13))
        for now in (dt.datetime(2026,12,29,7,24,tzinfo=TZ),
                    dt.datetime(2026,12,29,9,31,tzinfo=TZ),
                    dt.datetime(2026,12,28,8,0,tzinfo=TZ),
                    dt.datetime(2026,12,30,8,0,tzinfo=TZ)):
            with self.subTest(now=now), self.assertRaises(ValueError):
                validate(self.manual_payload(now),now,self.env)

    def test_manual_exact_owner_comment_and_freshness(self):
        now=dt.datetime(2026,12,29,8,0,tzinfo=TZ)
        for path,key,value in [
            (("comment",),"body","manual-carousel 2026-12-30"),
            (("comment",),"body","manual-carousel 2026-12-29\n"),
            (("comment",),"updated_at","2026-12-29T02:20:00Z"),
            (("comment","user"),"id",1),
            (("sender",),"id",1),
            (("issue",),"number",820),
            (("issue",),"locked",False),
        ]:
            data=self.manual_payload(now)
            node=data
            for name in path: node=node[name]
            node[key]=value
            with self.subTest(path=path,key=key), self.assertRaises(ValueError):
                validate(data,now,self.env)
        stale=self.manual_payload(now)
        stamp=(now-dt.timedelta(minutes=11)).astimezone(dt.timezone.utc).isoformat()
        stale["comment"]["created_at"]=stale["comment"]["updated_at"]=stamp
        with self.assertRaises(ValueError): validate(stale,now,self.env)
        with self.assertRaises(ValueError): validate(self.manual_payload(now),now,dict(self.env,GITHUB_RUN_ATTEMPT="2"))

    def test_delayed_recover_is_immutable_and_not_future(self):
        data=copy.deepcopy(self.payload);data["comment"]["body"]="recover 2026-12-28 13"
        self.assertEqual(validate(data,self.now+dt.timedelta(days=10),self.env),("recover","2026-12-28",13))
        for body in ("recover 2026-12-27 13","recover 2026-12-29 13","recover 2026-12-28 18"):
            data["comment"]["body"]=body
            with self.assertRaises(ValueError):validate(data,self.now+dt.timedelta(days=10),self.env)

    def test_live_comment_readback_rejects_edit_or_deleted(self):
        from unittest.mock import patch
        from manual_publish_event import verify_live_recovery
        comment=copy.deepcopy(self.payload["comment"]);comment["issue_url"]="https://api.github.com/repos/lazyinvestor1209/test-ai-platform/issues/800"
        issue=copy.deepcopy(self.payload["issue"])
        env={"RECOVERY_READ_TOKEN":"offline-fixture"}
        with patch("manual_publish_event._read_manual_json",side_effect=[comment,issue]):
            verify_live_recovery(self.payload,800,env)
        for changed in ({**comment,"body":"other"},{**comment,"updated_at":"changed"},{**comment,"id":99}):
            with patch("manual_publish_event._read_manual_json",side_effect=[changed,issue]),self.assertRaises(ValueError):
                verify_live_recovery(self.payload,800,env)
        with self.assertRaises(ValueError):verify_live_recovery(self.payload,800,{})
