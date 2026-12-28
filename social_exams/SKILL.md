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

## One-time setup
Actions → **SarkariPe Exams Instagram automation** → Run workflow → main.
1. Select **verify-existing-token**. This uses the existing Nursing repository
   `IG_ACCESS_TOKEN` in a read-only account-discovery and quota check. No media creation.
   The success marker is `EXAMS_ACCOUNT_VERIFIED`. If it succeeds, set repository
   variable `EXAMS_IG_TOKEN_SOURCE=existing`. If it fails, do not replace/revoke Nursing's token.
2. If existing authorization does not cover Exams, assign the professional Exams
   Instagram asset to a suitable Meta system user with publishing permissions and generate
   an appropriately scoped token if necessary. Store it as a GitHub Actions **secret**
   `EXAMS_IG_ACCESS_TOKEN` (not a variable). Select **verify-dedicated-token**.
   On success set variable `EXAMS_IG_TOKEN_SOURCE=dedicated`.
3. Optional: set the numeric `EXAMS_IG_USER_ID` if discovery needs it; it is always checked
   against the exact Exams username. Never use Nursing's Instagram ID.
4. Run **verify-gemini** to validate a live draft and inspect the six-card artifact.
   Normal scheduled generation uses Gemini by default, unless
   `EXAMS_GEMINI_ENABLED=false` is set. The already configured `GEMINI_API_KEY`
   is reused. Preview mode never accesses a secret.
5. Only after reviewing the account check, rendered cards and schedule, set
   `EXAMS_IG_PUBLISH_ENABLED=true`. Remove/set false to pause. The manual workflow
   has no publish option; the first scheduled run performs an additional exact-account,
   quota and ledger check before posting.

Check Actions jobs **verify-account**, **verify-gemini**, **preview-and-test**, and
**publish** for respective failures. The public workflow log purposely omits raw
provider errors. Never request or paste a token into chat, an issue, or a PR.
