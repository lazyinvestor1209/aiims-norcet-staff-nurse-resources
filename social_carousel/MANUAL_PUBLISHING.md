# Permanent owner-only Instagram manual publishing

Use the existing locked GitHub issues; never create another issue for these
commands. Comment one exact lowercase command without dates, spaces or
arguments:

| Command | Output |
| --- | --- |
| `mcq` | MCQ carousel |
| `concept` | Concept carousel |
| `visual` | Visual concept carousel with diagrams or illustrations |
| `quiz` | MCQ Reel with countdown, answer reveal and explanation |
| `reel` | Animated concept Reel |

- Nursing (@sarkaripe.nursing): [issue #800](https://github.com/lazyinvestor1209/aiims-norcet-staff-nurse-resources/issues/800)
- Exams (@sarkaripe.exams): [issue #886](https://github.com/lazyinvestor1209/aiims-norcet-staff-nurse-resources/issues/886)

These command names have no date restriction and are available around the
clock. A *particular comment event* must be fresh: its initial gate checks
age up to 30 minutes; the final publisher gate accepts up to 60 minutes from
that immutable timestamp. This is replay protection, not a calendar schedule.
A delayed, edited, deleted, unauthorized or rerun event must fail closed.
The exact owner account, repository, locked open issue, default-branch
workflow route, and first run attempt are checked. The command's current
comment and issue are read from GitHub using the workflow repository token
with `issues: read` before posting; no user access token is committed or
printed. The public action event does not receive credentials from comment
text.

The independent account ledger key derives from the original comment ID,
account and creation date (India time), not the current schedule, workflow
run or retry time. The Nursing Reel prefix maintains compatibility with its
existing ledger parser. A repeated delivery must not publish twice. Manual
commands do not mark nominal scheduled slots complete and the existing
recovery commands retain their own validation windows. All account publishing
paths must share the existing publication reservation/intent guard.

The publisher should record manual source, command, unique comment ID,
GitHub run ID, attempt outcome and the returned Instagram media ID. A missing
or ambiguous final media response must be reconciled from the existing
publication evidence before retrying, rather than posting again. Do not edit
a comment to launch a different post; use a fresh comment only if you intend
another publication and have checked the previous run's status.

## Offline verification

From the repository root:

```sh
python -m unittest discover -s social_carousel -p 'test_manual_publish_event.py'
```

The tests exercise all ten account-format gate combinations, exact command
matching, wrong issue/workflow/owner, first attempt, deterministic replay
keys, timestamp boundaries, live-read failures, edits, deletion and
credential-safe HTTP behavior. No live Instagram write or GitHub network call
is made by these tests.

For another account, add an explicit account/issue/workflow route with the
same shared gate, an account-scoped durable ledger and independent provider
credentials. Do not broaden the owner or issue allowlist or let untrusted
comment text reach a shell.
