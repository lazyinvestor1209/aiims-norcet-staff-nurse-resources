"""Offline tests of the permanent issue gate, never publish live media."""
import copy
import datetime as dt
import json
import unittest
from unittest.mock import MagicMock, mock_open, patch

from manual_publish_event import (
    COMMANDS, OWNER_ID, OWNER_LOGIN, REPOSITORY, REPOSITORY_ID, ROUTES,
    manual_candidate, manual_event, validate_manual, verify_live_manual,
    _read_manual_json, _NoRedirect, _API_ROOT, _MAX_RESPONSE,
)


# This arbitrary comment timestamp is deliberately unrelated to a fixed launch date.
STAMP = "2034-07-15T18:29:59Z"
NOW = dt.datetime.fromisoformat(STAMP[:-1] + "+00:00") + dt.timedelta(seconds=5)


def fixture(account, command, comment_id=123456):
    issue_num, workflows = ROUTES[account]
    owner = {"id": OWNER_ID, "login": OWNER_LOGIN}
    payload = {
        "action": "created",
        "repository": {"id": REPOSITORY_ID, "full_name": REPOSITORY,
                       "default_branch": "main", "owner": dict(owner)},
        "issue": {"number": issue_num, "locked": True, "state": "open"},
        "sender": dict(owner),
        "comment": {"id": comment_id, "user": dict(owner), "body": command,
                    "author_association": "OWNER", "created_at": STAMP,
                    "updated_at": STAMP},
    }
    env = {
        "GITHUB_EVENT_NAME": "issue_comment",
        "GITHUB_REF": "refs/heads/main",
        "GITHUB_REPOSITORY": REPOSITORY,
        "GITHUB_REPOSITORY_ID": str(REPOSITORY_ID),
        "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_ACTOR_ID": str(OWNER_ID),
        "GITHUB_RUN_ID": "987654",
        "GITHUB_WORKFLOW_REF": (f"{REPOSITORY}/.github/workflows/"
                                f"{workflows[COMMANDS[command]]}@refs/heads/main"),
    }
    return payload, env


class ManualPublishGateTests(unittest.TestCase):
    def test_all_ten_account_command_combinations(self):
        # Timestamp crosses IST midnight between creation and current time.
        for account in ROUTES:
            for command, kind in COMMANDS.items():
                with self.subTest(account=account, command=command):
                    payload, env = fixture(account, command)
                    self.assertTrue(manual_candidate(account, payload))
                    event = validate_manual(account, payload, NOW, env)
                    prefix = "reel-" if account == "nursing" and kind == "reel" else ""
                    self.assertEqual(event.key, prefix + "2034-07-15-manual-" + account + "-123456")
                    self.assertEqual((event.account, event.command, event.kind, event.content_type,
                                      event.run_id, event.comment_id),
                                     (account, command, kind, command, "987654", 123456))
                    self.assertEqual(event.created_at.isoformat(), "2034-07-15T18:29:59+00:00")

    def test_deterministic_idempotency_key(self):
        for account in ROUTES:
            for command in COMMANDS:
                payload, env = fixture(account, command)
                original = validate_manual(account, payload, NOW, env)
                retry_env = dict(env, GITHUB_RUN_ID="987655")
                retry = validate_manual(account, payload, NOW + dt.timedelta(minutes=1), retry_env)
                self.assertEqual(original.key, retry.key)
                independent = copy.deepcopy(payload)
                independent["comment"]["id"] += 1
                second = validate_manual(account, independent, NOW, env)
                self.assertNotEqual(original.key, second.key)
        p_n, e_n = fixture("nursing", "mcq")
        p_e, e_e = fixture("exams", "mcq")
        self.assertNotEqual(validate_manual("nursing", p_n, NOW, e_n).key,
                            validate_manual("exams", p_e, NOW, e_e).key)

    def test_reject_workflow_context(self):
        for account in ROUTES:
            for command in COMMANDS:
                payload, env = fixture(account, command)
                changes = {"GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF": "refs/heads/evil",
                           "GITHUB_REPOSITORY": "other/fork", "GITHUB_REPOSITORY_ID": "1",
                           "GITHUB_RUN_ATTEMPT": "2", "GITHUB_ACTOR_ID": "1", "GITHUB_RUN_ID": "",
                           "GITHUB_WORKFLOW_REF": REPOSITORY + "/.github/workflows/evil.yml@refs/heads/main"}
                for key, value in changes.items():
                    with self.subTest(account=account, command=command, key=key):
                        with self.assertRaises(ValueError):
                            validate_manual(account, payload, NOW, dict(env, **{key: value}))
                        absent = dict(env)
                        del absent[key]
                        with self.assertRaises(ValueError):
                            validate_manual(account, payload, NOW, absent)

    def test_reject_bad_owner_and_payload(self):
        modifications = [
            (("action",), "edited"), (("action",), "deleted"),
            (("repository", "id"), 1), (("repository", "full_name"), "fake/repo"),
            (("repository", "owner", "id"), 1), (("repository", "default_branch"), "other"),
            (("issue", "locked"), False), (("issue", "state"), "closed"),
            (("issue", "number"), 999), (("issue", "pull_request"), {}),
            (("sender", "id"), 1), (("sender", "login"), "another-user"),
            (("comment", "user", "id"), 1), (("comment", "user", "login"), "another-user"),
            (("comment", "author_association"), "MEMBER"), (("comment", "id"), True),
            (("comment", "id"), 0), (("comment", "id"), "123456"),
            (("comment", "updated_at"), "2034-07-15T18:30:00Z"),
            (("comment", "created_at"), "not-a-timestamp"),
        ]
        for account in ROUTES:
            for path, value in modifications:
                with self.subTest(account=account, path=path, value=value):
                    payload, env = fixture(account, "quiz")
                    node = payload
                    for part in path[:-1]:
                        node = node[part]
                    node[path[-1]] = value
                    with self.assertRaises(ValueError):
                        validate_manual(account, payload, NOW, env)

    def test_reject_non_exact_commands_and_preserve_old_command_routing(self):
        for command in ["MCQ", " mcq", "quiz ", "visual\n", "mcq 2034-07-15",
                        "mcq; echo bad", "unknown", None, ["mcq"],
                        "recover 2034-07-15 06", "exams-recover 2034-07-15 10",
                        "manual-carousel 2026-12-29", "exams-publish-now 2026-12-29"]:
            for account in ROUTES:
                payload, env = fixture(account, "mcq")
                payload["comment"]["body"] = command
                self.assertFalse(manual_candidate(account, payload))
                with self.assertRaises(ValueError):
                    validate_manual(account, payload, NOW, env)

    def test_wrong_issue_and_wrong_workflow(self):
        p, e = fixture("nursing", "quiz")
        self.assertFalse(manual_candidate("exams", p))
        with self.assertRaises(ValueError):
            validate_manual("exams", p, NOW, e)
        e["GITHUB_WORKFLOW_REF"] = fixture("nursing", "mcq")[1]["GITHUB_WORKFLOW_REF"]
        with self.assertRaises(ValueError):
            validate_manual("nursing", p, NOW, e)
        p, e = fixture("exams", "visual")
        with self.assertRaises(ValueError):
            validate_manual("nursing", p, NOW, e)

    def test_freshness_is_per_comment_not_fixed_calendar(self):
        p, e = fixture("exams", "concept")
        stamp = dt.datetime.fromisoformat(STAMP[:-1] + "+00:00")
        self.assertEqual(validate_manual("exams", p, stamp, e).command, "concept")
        self.assertEqual(validate_manual("exams", p, stamp + dt.timedelta(minutes=30), e).command, "concept")
        with self.assertRaises(ValueError):
            validate_manual("exams", p, stamp + dt.timedelta(minutes=30, seconds=1), e)
        self.assertEqual(validate_manual("exams", p, stamp + dt.timedelta(minutes=60), e, initial=False).command, "concept")
        with self.assertRaises(ValueError):
            validate_manual("exams", p, stamp + dt.timedelta(minutes=60, seconds=1), e, initial=False)
        with self.assertRaises(ValueError):
            validate_manual("exams", p, stamp - dt.timedelta(seconds=1), e)
        with self.assertRaises(ValueError):
            validate_manual("exams", p, stamp.replace(tzinfo=None), e)
        p["comment"]["created_at"] = p["comment"]["updated_at"] = "2099-02-03T01:02:03Z"
        later = dt.datetime(2099, 2, 3, 1, 3, tzinfo=dt.timezone.utc)
        self.assertEqual(validate_manual("exams", p, later, e).key, "2099-02-03-manual-exams-123456")

    def test_wrapper_schedule_and_recovery_unaffected(self):
        self.assertIsNone(manual_event("nursing", NOW, {"GITHUB_EVENT_NAME": "schedule"}))
        p, e = fixture("nursing", "mcq")
        e["GITHUB_EVENT_PATH"] = "event.json"
        with patch("manual_publish_event.Path.open", mock_open(read_data=json.dumps(p))):
            self.assertEqual(manual_event("nursing", NOW, e).command, "mcq")
            self.assertIsNone(manual_event("exams", NOW, e))
        p["comment"]["body"] = "recover 2034-07-16 06"
        with patch("manual_publish_event.Path.open", mock_open(read_data=json.dumps(p))):
            self.assertIsNone(manual_event("nursing", NOW, e))
        p["comment"]["body"] = "mcq"
        p["sender"]["id"] = 1
        with patch("manual_publish_event.Path.open", mock_open(read_data=json.dumps(p))):
            with self.assertRaises(ValueError):
                manual_event("nursing", NOW, e)


    def test_live_comment_and_issue_verification_for_all_commands(self):
        for account in ROUTES:
            for command in COMMANDS:
                with self.subTest(account=account, command=command):
                    p, e = fixture(account, command)
                    event = validate_manual(account, p, NOW, e)
                    issue = p["issue"]
                    comment = p["comment"]
                    comment["issue_url"] = f"{_API_ROOT}/issues/{issue['number']}"
                    with patch("manual_publish_event._read_manual_json", side_effect=[comment, issue]) as read:
                        verify_live_manual(event, dict(e, MANUAL_READ_TOKEN="fake-repo-token"))
                        self.assertEqual(read.call_count, 2)
                        self.assertEqual(read.call_args_list[0].args,
                                         ("/issues/comments/123456", "fake-repo-token"))
                        self.assertEqual(read.call_args_list[1].args,
                                         (f"/issues/{issue['number']}", "fake-repo-token"))

    def test_live_read_rejects_edit_delete_and_changed_issue(self):
        p, e = fixture("nursing", "quiz")
        event = validate_manual("nursing", p, NOW, e)
        issue = p["issue"]
        comment = p["comment"]
        comment["issue_url"] = f"{_API_ROOT}/issues/800"
        for changed in [
            dict(comment, updated_at="2034-07-15T18:30:05Z"),
            dict(comment, body="reel"),
            dict(comment, issue_url=f"{_API_ROOT}/issues/886"),
            dict(comment, user={"id": 1, "login": "another-user"}),
            dict(comment, id=42),
            dict(comment, author_association="MEMBER"),
            {},
        ]:
            with self.subTest(comment=changed):
                with patch("manual_publish_event._read_manual_json", side_effect=[changed, issue]):
                    with self.assertRaises(ValueError):
                        verify_live_manual(event, {"MANUAL_READ_TOKEN": "fake-repo-token"})
        for changed in [dict(issue, locked=False), dict(issue, state="closed"),
                        dict(issue, number=886), dict(issue, pull_request={}), {}]:
            with patch("manual_publish_event._read_manual_json", side_effect=[comment, changed]):
                with self.assertRaises(ValueError):
                    verify_live_manual(event, {"MANUAL_READ_TOKEN": "fake-repo-token"})
        with patch("manual_publish_event._read_manual_json", side_effect=ValueError("Unavailable")):
            with self.assertRaises(ValueError):
                verify_live_manual(event, {"MANUAL_READ_TOKEN": "fake-repo-token"})
        with patch("manual_publish_event._read_manual_json") as read:
            for env in [{}, {"MANUAL_READ_TOKEN": ""}, {"MANUAL_READ_TOKEN": "a\nb"}]:
                with self.assertRaises(ValueError):
                    verify_live_manual(event, env)
            read.assert_not_called()

    def test_http_reader_fixed_host_bounded_result_and_no_redirect(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.status = 200
        response.read.return_value = b'{"id": 1}'
        with patch("manual_publish_event.build_opener") as opener:
            opener.return_value.open.return_value = response
            self.assertEqual(_read_manual_json("/issues/800", "fake-repo-token"), {"id": 1})
            self.assertIsInstance(opener.call_args.args[0], _NoRedirect)
            self.assertIsNone(opener.call_args.args[0].redirect_request(
                None, None, 302, "", {}, "https://example.invalid/"))
            req = opener.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url, _API_ROOT + "/issues/800")
            self.assertEqual(req.get_method(), "GET")
            self.assertEqual(req.get_header("Authorization"), "Bearer fake-repo-token")
            self.assertEqual(opener.return_value.open.call_args.kwargs["timeout"], 10)
            response.read.assert_called_once_with(_MAX_RESPONSE + 1)
            response.read.return_value = b"x" * (_MAX_RESPONSE + 1)
            with self.assertRaisesRegex(ValueError, "verification unavailable"):
                _read_manual_json("/issues/800", "fake-repo-token")
            response.read.return_value = b"not JSON"
            with self.assertRaisesRegex(ValueError, "verification unavailable"):
                _read_manual_json("/issues/800", "fake-repo-token")
            opener.return_value.open.side_effect = OSError("fake-repo-token exposed")
            with self.assertRaises(ValueError) as err:
                _read_manual_json("/issues/800", "fake-repo-token")
            self.assertNotIn("fake-repo-token", str(err.exception))


if __name__ == "__main__":
    unittest.main()
