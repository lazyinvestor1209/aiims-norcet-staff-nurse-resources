# SarkariPe Exams Instagram publisher

Target only **@sarkaripe.exams**. The existing Nursing workflows, secrets, approved Nursing
template, ledger, media branches, and website must not be modified by this integration.

## Schedule (IST)
- 06:30: General awareness (static, evergreen questions at launch).
- 10:30: Quantitative aptitude.
- 14:30: Reasoning.
- 18:30: English.
- 22:30: Mixed revision.

These are a proposed first schedule staggered from the Nursing publishing times to reduce
simultaneous calls. No live scheduled posting until the owner enables it. GitHub schedules
may be delayed. Refuse execution outside the 90-minute delivery window or on a rerun.

## Rules
- Use the six-card sky-blue 1080×1350 brand: question, detailed simple-English answer,
  question, detailed simple-English answer, unanswered comment challenge, promotion.
- Put SSC-style practice and Easy/Medium at the top. No time of day printed. Use mainly
  easy one-step questions, at most one Medium if available. Avoid misleading or
  unverified previous-year labels; this first pool contains no authenticated PYQs.
- Gemini-first, using the existing secret and bounded alternate model. The model may
  draft wording/explanations only from the supplied public original practice records.
  Keep options, answers, source IDs and difficulty immutable. Independent-model review must
  pass; numeric claims, basic format, duplicate history and rendering fit are checked.
  If Gemini is unavailable, rate limited, returns invalid data or review rejects it, use
  the exact original reviewed records. If the original bank is exhausted, stop safely,
  not repeat questions or invent unsupported facts. Refill and review the bank regularly.
- The initial source bank has 442 original items (36 GK, 240 maths, 120 reasoning,
  46 English). The relatively small GK/English pools need replenishment after about
  11–12 full publishing days. Math/logic items are formula-generated variants.
  Do not claim that these are unique official exam questions or that any number of SSC
  mock tests is already live on the website. Promotional card uses no unverified statistics.
- Keep the Exams identity on every image. No unconfirmed Telegram link.
- Never log token, secret, raw response, private account IDs or user credentials. No
  command-line/URL query tokens. Only known-safe messages and a verified public post link.
- Separate durable state ref and media prefix. Do not publish without exact target
  account authorization, publishing-quota check, current-main checkout and write-ahead
  intent in the ledger. Any incomplete/ambiguous state blocks new posts pending manual
  reconciliation. Never blindly rerun after an ambiguous outcome.

## One-time setup (no live publication)

1. Set repository Actions **variable** `EXAMS_IG_USER_ID` to the numeric Instagram Graph account ID for @sarkaripe.exams. This is mandatory for live and read-only account verification. Do not use the Nursing ID, Facebook Page ID or an app-scoped identifier. The Exams publisher never uses account discovery or logs the configured ID.
2. Prefer a dedicated Meta token for credential isolation. Assign the professional Exams Instagram asset to the appropriate Meta system user with publishing permission, then store the token as repository Actions **secret** `EXAMS_IG_ACCESS_TOKEN`. Never replace, revoke or copy Nursing's existing token. Separate credentials do not guarantee independent API quotas.
3. Actions → **SarkariPe Exams Instagram automation** → Run workflow → main, mode **verify-dedicated-token**. It performs read-only direct exact-ID/username and quota checks; no media or ledger writes. The success marker is `EXAMS_ACCOUNT_VERIFIED`. If intentionally checking a previously authorized shared token instead, **verify-existing-token** is a separate read-only mode using the existing `IG_ACCESS_TOKEN`; this must not print or modify it.
4. Only select a token source after its account probe succeeds: repository variable `EXAMS_IG_TOKEN_SOURCE=dedicated` (preferred) or `existing` if explicitly chosen and authorized.
5. Run **verify-gemini** to validate a live draft and inspect the six-card artifact. Scheduled generation uses Gemini by default unless `EXAMS_GEMINI_ENABLED=false`. Store a dedicated Exams Gemini API key as repository Actions **secret** `EXAMS_GEMINI_API_KEY` (prefer a separate Google project for independent project rate limits). Nursing's `GEMINI_API_KEY` is never used by Exams; missing, rejected or quota-limited Exams generation uses the reviewed local bank, while a read-only live Gemini verification fails rather than claiming AI success. Preview mode never accesses any secret.
6. Only after the owner explicitly approves the account and schedule, reviews the rendered cards and has enough validated question reserve, set `EXAMS_IG_PUBLISH_ENABLED=true`. Remove/set false to pause. Manual workflow has no publish option. Each live run verifies exact account and quota before Gemini/render, then before reservation and again before durable publish intent. Missing or invalid ID, wrong account, revoked authorization, or unavailable quota stops publication safely. Reverify read-only after reauthorizing; do not retry an ambiguous publication.

Read-only account diagnostics use fixed categories: `EXAMS_CONFIG_ID_MISSING_OR_INVALID`, `EXAMS_CONFIG_TOKEN_MISSING`, `EXAMS_CONFIG_TOKEN_OR_API_VERSION_INVALID`, `EXAMS_DIRECT_ACCOUNT_PERMISSION_DENIED`, `EXAMS_DIRECT_ACCOUNT_UNAVAILABLE`, `EXAMS_ACCOUNT_IDENTITY_MISMATCH`, and `EXAMS_QUOTA_UNKNOWN_OR_EXHAUSTED`. They intentionally omit provider bodies and configured credential/account values. Check Actions jobs **verify-account**, **verify-gemini**, **preview-and-test**, and
**publish** for respective failures. The public workflow log purposely omits raw
provider errors. Never request or paste a token into chat, an issue, or a PR.
