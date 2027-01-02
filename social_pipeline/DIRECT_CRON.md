# Sole external scheduler (cron-job.org)
One job for Nursing + Exams, India time. Existing Cloudflare and native social schedules should be removed separately. The receiver has no time/account inputs and cannot be used to replay an arbitrary date.

After this PR is reviewed and merged, create a cron-job.org job:

- URL: `https://api.github.com/repos/lazyinvestor1209/test-ai-platform/actions/workflows/social-cron-dispatch.yml/dispatches`
- Method: POST
- Headers: `Authorization: Bearer <OWNER_FINE_GRAINED_PAT>`, `Accept: application/vnd.github+json`, `Content-Type: application/json`, `User-Agent: JustMockAI-external-clock`, `X-GitHub-Api-Version: 2026-03-10`
- Body: `{"ref":"main"}`
- Timezone Asia/Kolkata; custom hours 06, 10, 16, 19; minute 00, every day (IST).
- Owner fine-grained PAT scoped only to this actual repository; Actions read/write, Metadata read (automatic), short expiration. Never put token in this file or a URL.
- Test Run: with the pinned API version, HTTP 200 returns a workflow run ID. Older API behavior may return 204; either is API acceptance, not proof of posting. Verify receipt in this workflow's actual Actions run. Current source/voice/full release admissions remain held: this is a **real scheduler diagnostic** with no publication, provider or journal writes.

Only an independently approved full publisher release can turn on the dispatch job. In later release use the SAME owner PAT as repository Actions secret `GH_SOCIAL_DISPATCH_TOKEN`: source receiver currently verifies owner actor and GITHUB_TOKEN downstream would be a bot. No extra PAT needed now; diagnostic does not use this secret. GitHub Actions' ephemeral token writes only the append-only clock state refs; no Cloudflare token.

The active dispatcher reuses prospective worker's verified workflow/contract/route pins, exact head, intent and bounded retry logic, authoritative published ledger and stable nominal slot journal checks. Clock state persists in two `social-cron-state-v1/{account}` Git refs; atomic non-force commits reserve before POST, and uncertain sends are reconciled by run ID/request ID instead of blindly retried. Never delete or rewrite these refs. A successful dispatch is NOT publication. Release must start no earlier than 3 Jan 2027 IST; historical slots are not reactivated. A verified prior permalink advances the cursor; future missed slots after the approved release cursor are eligible on the next wake.

Currently recurring-reel remains source-only and no admitted full production route exists; a full reel and carousel receiver with real provider/voice/publish admission, durable shared slot journal, and authoritative verified ledger output must be integrated and reviewed before setting release. The legacy renderer is never used as a fallback. Keep all admissions null until that review. This PR does not activate external account scheduling, invoke any live publish workflow, or alter native/Cloudflare trigger files.
