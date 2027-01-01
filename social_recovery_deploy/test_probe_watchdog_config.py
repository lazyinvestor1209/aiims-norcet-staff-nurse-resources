import importlib.util,json
from pathlib import Path
import unittest
from unittest import mock
spec=importlib.util.spec_from_file_location("probe",Path(__file__).with_name("probe_watchdog_config.py"))
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
SECRET="unique-private-fixture-value"
class Fake:
    def __init__(self):
        self.calls=[]
    def get(self,label):
        self.calls.append(label)
        if label=="active":return {"deployments":[{"versions":[{"version_id":p.VERSION,"percentage":100}]}]}
        if label=="latest":return {"id":p.VERSION,"bindings":[{"name":"GH_RECOVERY_TOKEN","type":"secret_text","text":SECRET},
                 {"name":"RECOVERY_COORDINATOR","type":"durable_object_namespace","class_name":"RecoveryCoordinator","namespace_id":SECRET},
                 {"name":SECRET,"type":"plain_text","text":SECRET}],"exports":None,"unexpected":SECRET}
        if label=="exact":return {"id":p.VERSION,"env":{"GH_RECOVERY_TOKEN":{"type":"secret_text","text":SECRET}},
                           "exports":{"RecoveryCoordinator":{"type":"durable-object","storage":"sqlite","secret":SECRET}}}
        if label=="settings":return {"bindings":[{"name":"RECOVERY_ARMED","type":"plain_text","text":SECRET}]}
        if label=="known-secret":return {"name":"GH_RECOVERY_TOKEN","type":"secret_text","text":SECRET}
        raise AssertionError("unexpected call")
class Tests(unittest.TestCase):
    def test_shapes_and_fixed_names_no_values(self):
        f=Fake();o=p.observe(f);serialized=json.dumps(o)
        self.assertNotIn(SECRET,serialized)
        self.assertEqual(f.calls,["active","latest","exact","settings","known-secret"])
        self.assertEqual(o["latest"]["env"]["shape"],"absent")
        self.assertEqual(o["latest"]["bindings"]["GH_RECOVERY_TOKEN"],"secret_text")
        self.assertEqual(o["latest"]["exports_shape"],"null")
        self.assertEqual(o["exact"]["env"]["GH_RECOVERY_TOKEN"],"secret_text")
        self.assertTrue(o["exact"]["do_export_storage_sqlite"])
        self.assertEqual(o["known-secret"]["type"],"secret_text")
    def test_active_drift_stops(self):
        f=Fake();f.get=lambda _: {"deployments":[{"versions":[{"version_id":"different","percentage":100}]}]}
        with self.assertRaises(p.Hold):p.observe(f)
    def test_get_allowlist_no_other_target(self):
        r=p.Reader("synthetic-test-token-123456",opener=mock.Mock())
        with self.assertRaises(p.Hold):r.get("unexpected")
        r.opener.open.assert_not_called()
    def test_gate_rejects_untrusted_context(self):
        with self.assertRaises(p.Hold):p.gate({"GITHUB_EVENT_NAME":"pull_request"})
if __name__=="__main__":unittest.main()
