import datetime as dt
import unittest
from unittest.mock import Mock,patch
import os
import launch_event as e
import publish as p

NOW=dt.datetime(2026,12,28,19,15,tzinfo=dt.timezone.utc)
ENV={"GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":e.REPO,"GITHUB_REPOSITORY_ID":e.REPO_ID,
     "GITHUB_REPOSITORY_OWNER_ID":str(e.OWNER_ID),"GITHUB_WORKFLOW_REF":e.WORKFLOW_REF,
     "GITHUB_RUN_ATTEMPT":"1","GITHUB_RUN_ID":"123","GITHUB_EVENT_NAME":"issue_comment"}
def comment():
    owner={"id":e.OWNER_ID,"login":e.OWNER_LOGIN}
    return {"action":"created","repository":{"full_name":e.REPO,"id":int(e.REPO_ID),"fork":False,"default_branch":"main","owner":owner},
            "issue":{"number":e.ISSUE,"locked":True,"state":"open"},"sender":owner.copy(),
            "comment":{"id":987,"user":owner.copy(),"author_association":"OWNER","body":e.COMMAND,
                       "created_at":NOW.isoformat(),"updated_at":NOW.isoformat()}}

class LaunchTests(unittest.TestCase):
    def test_exact_owner_and_context(self):
        self.assertEqual(e.validate(comment(),NOW,ENV),("first",e.FIRST,6))
        for path,bad in [("sender",{"id":12,"login":"attacker"}),("issue",{"number":862,"locked":False,"state":"open"}),("action","edited")]:
            c=comment();c[path]=bad
            with self.assertRaises(ValueError):e.validate(c,NOW,ENV)
        for k,bad in [("GITHUB_REF","refs/heads/evil"),("GITHUB_RUN_ATTEMPT","2"),("GITHUB_WORKFLOW_REF","fake")]:
            with self.assertRaises(ValueError):e.validate(comment(),NOW,{**ENV,k:bad})
        with self.assertRaises(ValueError):e.validate(comment(),NOW+dt.timedelta(minutes=21),ENV)
        with self.assertRaises(ValueError):e.validate(comment(),e.END,ENV)
    def test_schedule_exact_cron_and_one_time_year(self):
        env={**ENV,"GITHUB_EVENT_NAME":"schedule"}
        self.assertEqual(e.validate({"schedule":e.CRON},NOW,env),("scheduled",e.SECOND,14))
        for payload,when in [({"schedule":"30 0 * * *"},NOW),({"schedule":e.CRON},NOW.replace(year=2027))]:
            with self.assertRaises(ValueError):e.validate(payload,when,env)
    def test_second_after_verified_first_only(self):
        data=p.fresh();self.assertFalse(e.permitted("scheduled",data,NOW))
        first={"status":"published","kind":"carousel","trigger":e.FIRST_TRIGGER,"permalink_verified":True,
               "media_id":"123","permalink":"https://www.instagram.com/p/abc/","verified_at":NOW.isoformat()}
        data["slots"][e.FIRST]=first
        self.assertFalse(e.permitted("scheduled",data,NOW+dt.timedelta(seconds=599)))
        self.assertTrue(e.permitted("scheduled",data,NOW+dt.timedelta(seconds=600)))
        self.assertFalse(e.permitted("scheduled",data,NOW+dt.timedelta(seconds=3601)))
        for field,bad in [("permalink_verified",False),("trigger","schedule"),("verified_at","bad"),("permalink","https://example.com/p/a")]:
            data["slots"][e.FIRST]={**first,field:bad}
            self.assertFalse(e.permitted("scheduled",data,NOW+dt.timedelta(seconds=601)))
    def test_one_time_gate_blocks_before_meta(self):
        state=Mock(data=p.fresh())
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"17841476010893269"}),patch.object(p,"State",return_value=state),patch.object(p,"current_main"),patch.object(p,"meta") as meta:
            p.live(authorize_fn=lambda now:(e.SECOND,14),gate=lambda data,now:False)
            meta.assert_not_called();state.save.assert_not_called()
    def test_launch_uses_distinct_nonregular_slots(self):
        self.assertNotEqual(e.FIRST,e.SECOND)
        self.assertNotIn(e.FIRST,[e.DAY+"-"+n for n in ["0600","1000","1400","1800"]])
        from bank import subject_for
        self.assertNotEqual(subject_for(6,dt.date.fromisoformat(e.DAY)),subject_for(14,dt.date.fromisoformat(e.DAY)))
    def test_dedicated_only_and_pause_enforced(self):
        with patch.object(e,"event",return_value=("first",e.FIRST,6)),patch.dict(os.environ,{"EXAMS_LAUNCH_PHASE":"first","EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"dedicated"},clear=True):
            self.assertEqual(e.auth(NOW),(e.FIRST,6))
            os.environ["EXAMS_IG_TOKEN_SOURCE"]="existing"
            with self.assertRaises(ValueError):e.auth(NOW)
            os.environ["EXAMS_IG_TOKEN_SOURCE"]="dedicated";os.environ["EXAMS_IG_PUBLISH_ENABLED"]="false"
            with self.assertRaises(ValueError):e.auth(NOW)
if __name__=="__main__":unittest.main()
