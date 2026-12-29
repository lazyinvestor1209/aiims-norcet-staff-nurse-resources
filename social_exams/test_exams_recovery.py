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

    def test_owner_only_new_locked_issue_context(self):
        payload,env=fixture("exams-recover 2026-12-29 10",at(10,5))
        for path,value in [(("issue","number"),800),(("issue","locked"),False),(("issue","state"),"closed"),(("issue","pull_request"),{}),(("sender","id"),123),(("sender","login"),"other"),(("comment","user","id"),123),(("comment","author_association"),"MEMBER"),(("comment","updated_at"),"2026-12-29T00:00:00Z"),(("repository","id"),123),(("repository","default_branch"),"dev"),(("action",),"edited")]:
            bad=copy.deepcopy(payload);node=bad
            for key in path[:-1]:node=node[key]
            node[path[-1]]=value
            with self.subTest(path=path),self.assertRaises(ValueError):r.validate(bad,at(10,10),env)
        for key,value in [("GITHUB_RUN_ATTEMPT","2"),("GITHUB_REF","refs/heads/other"),("GITHUB_EVENT_NAME","workflow_dispatch"),("GITHUB_REPOSITORY_ID","999")]:
            with self.subTest(key=key),self.assertRaises(ValueError):r.validate(payload,at(10,10),dict(env,**{key:value}))

    def test_freshness_and_window(self):
        for body,created,now in [("exams-recover 2026-12-29 10",at(9,59),at(10,0)),("exams-recover 2026-12-29 10",at(10,1),at(10,12)),("exams-recover 2026-12-29 10",at(11,25),at(11,31)),("exams-recover 2026-12-29 06",at(7,31),at(7,31)),("exams-recover 2026-12-29 13",at(13),at(13)),("exams-recover 2026-12-28 10",at(10),at(10)),("exams-recover 2026-12-29 10\n",at(10),at(10))]:
            payload,env=fixture(body,created)
            with self.subTest(body=body,now=now),self.assertRaises(ValueError):r.validate(payload,now,env)
        payload,env=fixture("exams-recover 2026-12-29 10",at(10,1))
        self.assertEqual(r.validate(payload,at(10,25),env,initial=False)[0],"recover")
        with self.assertRaises(ValueError):r.validate(payload,at(10,32),env,initial=False)

    def test_retired_extra_command_rejected(self):
        for body in ("exams-publish-now 2026-12-29","exams-publish-now 2027-01-01"):
            payload,env=fixture(body,at(8))
            with self.assertRaises(ValueError):r.validate(payload,at(8),env)

    def test_recovered_nominal_skip_before_meta_and_historic_extra_preserved(self):
        for slot,hour in [("2026-12-29-0600",6),("2026-12-29-1000",10),("2026-12-29-2000",20),("2026-12-29-2200",22)]:
            data=p.fresh();data["slots"][slot]={"status":"published"}
            state=Mock(data=data)
            with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"202"}),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta") as meta,patch.object(p.tempfile,"TemporaryDirectory",return_value=Mock()):
                p.live(authorize_fn=lambda now:(slot,hour),trigger="owner_recovery")
                meta.assert_not_called();state.save.assert_not_called()
        data=p.fresh();data["slots"]["2026-12-29-0630"]={"status":"published"}
        state=Mock(data=data)
        with patch.dict(os.environ,{"EXAMS_IG_USER_ID":"202"}),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta") as meta,patch.object(p.tempfile,"TemporaryDirectory",return_value=Mock()):
            p.live(authorize_fn=lambda now:("2026-12-29-0600",6),trigger="owner_recovery")
            meta.assert_not_called();state.save.assert_not_called()

    def test_historic_extra_ledger_remains_valid(self):
        data=p.fresh()
        data["slots"]["2026-12-29-extra"]={"status":"published","kind":"carousel","media_id":"123","permalink_verified":True,"permalink":"https://www.instagram.com/p/example/","topics":["Percentage"]}
        p.validate_state(data)
        self.assertEqual(p.topics_on_date(data["slots"],dt.date(2026,12,29)),{"Percentage"})

    def test_owner_publisher_requires_opt_in_and_dedicated(self):
        with patch.object(p,"main_context"),patch.object(p,"event_mode",return_value=("recover","2026-12-29-1000",10)) as event:
            with patch.dict(os.environ,{},clear=True),self.assertRaises(RuntimeError):p.authorize_owner(at(10))
            with patch.dict(os.environ,{"EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"shared"},clear=True),self.assertRaises(RuntimeError):p.authorize_owner(at(10))
            event.assert_not_called()
            with patch.dict(os.environ,{"EXAMS_IG_PUBLISH_ENABLED":"true","EXAMS_IG_TOKEN_SOURCE":"dedicated"},clear=True):self.assertEqual(p.authorize_owner(at(10)),("2026-12-29-1000",10))
            event.assert_called_once_with(at(10),initial=False)

if __name__=="__main__":unittest.main()
