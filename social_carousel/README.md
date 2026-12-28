# SarkariPe Nursing — scheduled carousel publisher

This is a standalone publisher for the previously approved sky-blue five-slide
carousel design. It reads only the existing nursing question bank and does not
modify learner files, the website, existing CI, deployment configuration, or
any study automations. It uses no paid model, paid image generator, or paid
scheduler. A public repository with the standard GitHub-hosted runner and
Meta's official Instagram API are required.

## Schedule

| IST | GitHub cron (UTC) |
|---|---|
| 06:00 | `30 0 * * *` |
| 10:00 | `30 4 * * *` |
| 14:00 | `30 8 * * *` |
| 19:00 | `30 13 * * *` |
| 21:00 | `30 15 * * *` |

GitHub's schedule is best-effort, not a precise real-time guarantee. The script
skips a slot if execution starts over 90 minutes late. Reruns are blocked.
The owner-approved integration merge triggers a fresh main preview and one
bootstrap test; explicit manual dispatch is also available for recovery.
The test replaces the nearest
slot that day. Subsequent scheduled posts are gated on a durable, verified
test permalink and are paused if `IG_PUBLISH_ENABLED` is set to `false`.

## One-time authorization and activation (owner)

1. Open [Meta for Developers](https://developers.facebook.com/apps/) and create
   or select an app owned by the SarkariPe account. Set up Instagram API with
   Unified Login (Facebook Login for Business), General configuration and a
   system-user access token. Assign the professional Instagram asset
   **@sarkaripe.nursing** and grant `instagram_basic` and
   `instagram_content_publish` to the token, with the content task on the
   Instagram asset. App role/access and any required
   Meta review or business verification depend on the app configuration.
2. In the official Meta dashboard, obtain a suitable system-user
   access token. Never share it in chat, paste it into code, or commit it.
   A vidIQ token is not interchangeable with a separate Meta app token.
3. In this repository's **Settings → Secrets and variables → Actions**, add
   repository **secret** `IG_ACCESS_TOKEN`. The default API version is
   `v25.0`; override with the repository variable `IG_API_VERSION` if Meta
   indicates another supported version. Leave `IG_PUBLISH_ENABLED` unset
   (the verified-test gate prevents scheduling) or set it to `false` to pause
   even after a verified test. Account discovery uses
   `graph.facebook.com/{version}/me/assigned_instagram_accounts`. If discovery
   is unavailable, set repository variable `IG_USER_ID` to the actual
   Graph Instagram account ID from the Meta asset, not a Facebook Page ID
   or third-party app's scoped ID. Every run checks its exact username.
4. Merge the reviewed workflow only after PR CI and preview validation pass.
   The narrowly scoped main push workflow runs another preview, then
   independently verifies the token's exact account and publishing quota.
   For additional read-only diagnosis, open Actions → **SarkariPe Nursing
   Instagram carousels** → Run workflow on main with `verify_account` true.
5. The approved merge's bootstrap, or a main dispatch with `publish_test`
   true and `verify_account` false, publishes exactly one test
   and verifies its carousel permalink. A durable confirmed test enables
   the next scheduled slots without interactive per-post confirmation unless
   the pause variable is set to `false`. If explicitly paused, set repository
   variable `IG_PUBLISH_ENABLED` to `true` after verifying the test. Set it to
   `false` immediately if you want to pause the scheduled pipeline. This pause
   does not cancel the separately authorized initial test. Do not publish queued
   vidIQ drafts for the same slots; preserve the existing separate editorial
   automation as review-only. No workflow should publish twice to this account.

The system-user access token can expire or be revoked; renew the token
in the secret store before expiry. No token or credential is printed to logs
or written to Git. An expired token, wrong account, absent permission, or
failed validation stops publication.

## Content and rendering

- The delivered layout adapts the actual approved sky-blue template with
  Inter typography, original open-book logo, mint correct answer, Instagram
  handle on every slide, and a branded unanswered comment challenge on
  slide five with the website and Telegram link.
- Three distinct, explicitly **Easy** questions are required for every
  carousel. Slides 1–4 contain two question/answer pairs; slide 5 is
  question three with all four options and a comment CTA, never its
  answer, rationale or takeaway. Missing, conflicting, Medium and
  Difficult/Hard labels are excluded; no harder fallback or automatic
  difficulty reassignment is allowed. This uses 15 questions a day.
  Independent source-based or recall-based questions are preferred,
  with exam attribution from the published question-level source record.
  If insufficient, the publisher may use existing original clinical-reference
  practice marked **NORCET-style practice** (not a past-paper claim).
  Unlabelled, unverified, unsupported, mismatched, lengthy or non-fitting
  questions are excluded. This is deterministic reuse of existing authored
  educational material, not a medical LLM or new clinical validation.
- All questions have four distinct options; the answer must match the
  labelled key. The explanation and takeaway are extracted from the
  source record without generating unsupported claims. The source links
  and question IDs are recorded for traceability, not advertised as
  official verbatim exam questions.
- The compact final-slide promotion links to free website practice and
  Telegram without numerical claims. The old promo renderer remains
  available for historical previews but is not used by the live selector.
- The selection rotates chapters, prioritizes NORCET-attributed practice
  over other government exam adaptations and original practice, and
  never automatically selects a reserved/published exact stem or question
  ID again. Two previously published Pediatrics stems are seeded; the
  cardiovascular bank is excluded initially because the earlier cardiac
  carousel's exact stems are not available for reconciliation. External
  legacy/manual publications and semantic duplicates need additional
  review; this is not a guarantee against all paraphrases.

## State, public assets, and failure recovery

A separate orphan branch `sarkaripe-social-publisher-state` records non-secret
slot, question, evidence and publication IDs and the one-time activation gate.
The scheduler publishes five
public JPEGs on a short-lived orphan ref under
`sarkaripe-social-media/YYYY-MM-DD-HH`, then provides their public image URLs to
Meta. After a confirmed publication it deletes only the temporary ref it
created. Only the ledger remains in the durable branch. Uncertain or failed
uploads intentionally retain the media ref for investigation; prune manually
after reconciliation. GitHub may retain unreachable objects for a period.
No image assets are committed to the website's default branch. A separate
external deployment service may notice newly pushed branches; every ledger
and media commit uses the `[CF-Pages-Skip]` Cloudflare Pages skip prefix.
Ensure its production branch stays main and exclude these prefixes from
preview builds if needed. No deployment settings are modified by this change.

Before sending `media_publish`, the publisher commits a write-ahead
`publishing` marker. A lost response or crash is not retried blindly. A
repeated or ambiguous slot refuses to create a second public post, and a
missing access token cannot create anything. Inspect the account, Meta's
container and media history and the state branch before manually reconciling
an ambiguous status. Do not delete the state branch or remove used hashes to
force a retry. A successful API response records the media ID and attempts
a verified permalink lookup; a permalink lookup error does not trigger republishing.
If the test was published but permalink verification failed, dispatch
`publish_test` again: a new dispatch only checks the existing media ID,
never sends another post. Scheduling stays gated until verification succeeds.
Git push operations never force-push the durable ledger or touch main.

## Local / CI dry run

Install Pillow, Inkscape, fontconfig and Inter (on Ubuntu, `python3-pil`,
`inkscape`, `fonts-inter`). From repository root:
```sh
python3 -m unittest discover -s social_carousel -p 'test_*.py' -v
python3 social_carousel/verify_daily.py
python3 social_carousel/publisher.py --dry-run --slot 6
```
This creates five portrait JPEGs, caption and evidence in `social-preview/`.
No network publishing, repository mutation, or secret is needed for a preview.
The GitHub pull-request job validates the real bank across all five slots.

Official setup references:
- https://developers.facebook.com/docs/graph-api/reference/user/assigned_instagram_accounts/
- https://developers.facebook.com/docs/business-management-apis/system-users/install-apps-and-generate-tokens/
- https://developers.facebook.com/docs/graph-api/reference/shadow-ig-user/content_publishing_limit/
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule
