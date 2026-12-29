import copy
import datetime as dt
import unittest
from recovery_event import validate, TZ

class TestRecoveryEvent(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime(2026,12,29,13,10,tzinfo=TZ)
        self.env={"GITHUB_EVENT_NAME":"issue_comment","GITHUB_REF":"refs/heads/main",
                  "GITHUB_REPOSITORY":"lazyinvestor1209/aiims-norcet-staff-nurse-resources","GITHUB_RUN_ATTEMPT":"1"}
        owner={"id":360935507,"login":"lazyinvestor1209"}
        self.payload={"action":"created","repository":{"full_name":self.env["GITHUB_REPOSITORY"],"default_branch":"main","owner":owner.copy()},
          "issue":{"number":800,"locked":True,"state":"open"},"sender":owner.copy(),
          "comment":{"id":42,"user":owner.copy(),"author_association":"OWNER","body":"probe 2026-12-29 13",
                     "created_at":"2026-12-29T07:39:00Z","updated_at":"2026-12-29T07:39:00Z"}}
    def test_probe_and_recover(self):
        self.assertEqual(validate(self.payload,self.now,self.env),("probe",13))
        self.payload["comment"]["body"]="recover 2026-12-29 13"
        self.assertEqual(validate(self.payload,self.now,self.env),("recover",13))
    def test_all_slots_on_future_calendar_date(self):
        for hour in (8,13,20):
            with self.subTest(hour=hour):
                now=dt.datetime(2027,1,1,hour,10,tzinfo=TZ)
                candidate=copy.deepcopy(self.payload)
                candidate["comment"]["body"]=f"recover 2027-01-01 {hour:02d}"
                stamp=(now-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).isoformat()
                candidate["comment"]["created_at"]=candidate["comment"]["updated_at"]=stamp
                self.assertEqual(validate(candidate,now,self.env),("recover",hour))
    def test_old_morning_recovery_rejected(self):
        now=dt.datetime(2026,12,29,6,15,tzinfo=TZ)
        data=copy.deepcopy(self.payload);data["comment"]["body"]="recover 2026-12-29 06"
        stamp=(now-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).isoformat()
        data["comment"]["created_at"]=data["comment"]["updated_at"]=stamp
        with self.assertRaises(ValueError): validate(data,now,self.env)
    def test_reject_malformed_and_untrusted_events(self):
        for path,key,value in [
            ((),"action","edited"), (("repository",),"full_name","untrusted/repo"),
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
        for key,value in [("GITHUB_EVENT_NAME","push"),("GITHUB_REF","refs/heads/stale"),("GITHUB_REPOSITORY","other/r"),("GITHUB_RUN_ATTEMPT","2")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(self.payload,self.now,dict(self.env,**{key:value}))
        for now in [dt.datetime(2026,12,29,13,22,tzinfo=TZ),dt.datetime(2026,12,29,14,31,tzinfo=TZ),dt.datetime(2026,12,30,13,10,tzinfo=TZ),dt.datetime(2026,12,29,13,8,tzinfo=TZ)]:
            with self.assertRaises(ValueError):
                validate(self.payload,now,self.env)

    def test_cutover_and_retired_owner_manual_command(self):
        for day,hour,body in ((dt.date(2026,12,29),8,"recover 2026-12-29 08"),
                              (dt.date(2026,12,29),8,"manual-carousel 2026-12-29"),
                              (dt.date(2026,12,29),18,"recover 2026-12-29 18"),
                              (dt.date(2026,12,28),13,"recover 2026-12-28 13")):
            now=dt.datetime.combine(day,dt.time(hour,5),tzinfo=TZ)
            data=copy.deepcopy(self.payload);data["comment"]["body"]=body
            stamp=(now-dt.timedelta(minutes=1)).astimezone(dt.timezone.utc).isoformat()
            data["comment"]["created_at"]=data["comment"]["updated_at"]=stamp
            with self.subTest(body=body), self.assertRaises(ValueError):
                validate(data,now,self.env)

    def test_nominal_start_comment_boundary(self):
        for mode in ("probe", "recover"):
            for minute in (-1,0):
                with self.subTest(mode=mode,minute=minute):
                    candidate=copy.deepcopy(self.payload)
                    candidate["comment"]["body"]=f"{mode} 2026-12-29 13"
                    stamp=(dt.datetime(2026,12,29,13,tzinfo=TZ)+dt.timedelta(minutes=minute)).astimezone(dt.timezone.utc).isoformat()
                    candidate["comment"]["created_at"]=candidate["comment"]["updated_at"]=stamp
                    now=dt.datetime(2026,12,29,13,5,tzinfo=TZ)
                    if minute < 0:
                        with self.assertRaises(ValueError): validate(candidate,now,self.env)
                    else:
                        self.assertEqual(validate(candidate,now,self.env),(mode,13))
