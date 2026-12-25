# GovtPrep — Phase 1: unified government exam platform

Date: 25 December 2026. Working brand: GovtPrep. Independent study platform, not an official government service. Check domain and trademark availability before finalizing the name.

## Baseline and migration

- Existing public nursing repository: `lazyinvestor1209/aiims-norcet-staff-nurse-resources`. Nursing checkout baseline: `d95a9b739eb98d16af5d4dc0f48c3b69ebc17d44`. Keep the current Pages URL, question Markdown, IDs, source paths, browser storage keys, all quizzes, progress, all five automations, CI and active claims.
- SSC source: `lazyinvestor1209/govprep`, merged main at `e0f7f26859142a483b0836e02b0c55fcd7f2ae75` (PR #65). The user explicitly authorized migration of existing SSC questions to the public nursing repository. Only the source repository's approved `scripts/build-public.mjs` output was migrated. The 28 runtime files (HTML, CSS and 26 JavaScript modules) are located at `website/exams/ssc/`. Only the migrated index wrapper was adapted for the umbrella brand/links. Runtime modules, question IDs, practice and mock content, options, answer keys, scoring, sections, history keys and the blank ranked configuration remain byte-for-byte source assets. Do **not** import private docs, ranked SQL seeds, staging credentials, tests, drafts, unapproved files or unpublished PR candidates into the public question package.
- Source inventory at that revision: 328 practice IDs across profiles (326 selectable for CGL), 54 chapter mocks, 5 held-out mini mocks, 3 full simulations, 688 fixed mock slots (608 distinct fixed item IDs; the revision full mock overlaps mini-mock items by design), zero authenticated PYQ questions. 936 distinct public practice/fixed question IDs in total across profiles. Five ranked seed questions stay private and are excluded. Seven exam profiles; non-CGL coverage is a starter bank. Do not count the SSC inventory as new original authored questions or include it in nursing's 40,000 target. Nursing metrics remain independently generated, not replaced by static counts.
- Preserve open SSC PR #66 and other concurrent SSC work. It was not merged by this migration. Follow up with the SSC lane to merge eligible work on its original branch after required checks and then synchronize approved public assets to this host. Treat the migrated copy as a pinned release, not a second independent authoring fork. Once the owner approves a repository consolidation cutover, move the authoring/checkpoint workflow into an appropriate private development repository and retire the old source only after all open PRs and history are reconciled. Do not delete either repository or modify automations here.
- Browser-local history is origin-scoped. Existing nursing learners keep their current origin and paths; SSC history stored on a different origin cannot silently transfer. Preserve SSC keys and existing scoring. Implement an explicit consent-driven export/import or account migration with deduplication before switching hosts; never collect user histories through GitHub.

## Exam organization

```
GovtPrep
  /exams/                         Exam-family chooser
  /?library=1                     Nursing & Staff Nurse chapter library (existing)
  /?doc=Chapters/...              Existing nursing reader / quiz deep links (unchanged)
  /exams/ssc/#practice            SSC exam / subject / chapter / topic
    CGL, CHSL, MTS, GD, CPO, Stenographer, Selection Post
    Practice, chapter mocks, concept videos, verified PYQ library
  /exams/ssc/#mock                SSC mock series
  /exams/ssc/#progress            SSC local learning history
  /policies/*.html                Shared policy and support pages
```

Nursing is an exam family, not synonymous with NORCET. Relevant national, state and armed forces recruitment scopes share the existing nursing chapter catalog. SSC uses the existing seven profiles and catalog filters. Future families (Railways, banking, state PSC, defence, teaching) should be added only with actual coverage and their own examination profiles. Do not mix clinical and nonclinical content or claim unverified exam applicability. Current public root remains the nursing workspace to avoid breaking deployed URLs, SEO, progress or regression gates. The All exams entry is available across both workspaces.

Reference patterns: [Testbook exam catalog](https://testbook.com/prep/), [Testbook SSC test series](https://testbook.com/ssc-cgl/test-series), [Adda247 exam families](https://www.adda247.com/), [Oliveboard SSC test categories](https://www.oliveboard.in/ssc-cgl-mock-test/). Use the useful information architecture (exam family, exam, subject/topic, practice type), not their proprietary designs or content.

## Commercial launch: gated sequence

1. **Current phase (no spend)**: umbrella chooser, public SSC snapshot, preserve existing nursing experience, add About, Contact, Privacy, Terms, Refund/Cancellation, Digital Access and Disclaimer routes. The pages describe the free product only; they are not a final legal review or Razorpay approval. No checkout, subscriptions, accounts, ads, tracking or new data collection activated. Verify nested-route deployment and existing nursing + SSC learner flows.
2. **Owner decisions**: approve brand/domain, business structure with a qualified adviser, merchant KYC and GST/tax treatment as applicable, actual legal entity/operator, service address, support email and phone, grievance officer name/designation/contact, support hours, refund/cancellation and digital activation/expiry terms. Review applicable Consumer Protection (E-Commerce) Rules and phased DPDP Act/Rules obligations including notices, retention, rights, children/age handling and consent. Never invent or publish the owner's personal address or guessed contacts. Public GitHub issues are for non-sensitive free-site corrections only.
3. **Commercial hosting staging**: choose a commercial domain and Cloudflare Workers/Pages. GitHub remains source control, not the commercial storefront. GitHub Pages prohibits primary business/transaction/SaaS operation and should not handle passwords or credit-card details. Retain existing free links until verified migration; set stable redirects and canonicals with a custom domain where appropriate. Do not buy a domain or provision a billable service without approval.
4. **Private content storage + account**: keep current free banks publicly available as already exposed. Never treat public Git history as a private paywall. Store future premium and ranked questions/keys in a private repository/database/storage, not in published JavaScript, static Markdown, public build output or public git branches. Shared public catalog metadata: family, exam, stage, subject, chapter, topic, published counts, resource kind and revision. Use stable IDs namespaced by family/source and a versioned content manifest; shared topic mappings are not duplicate content records. Reuse SSC's existing Supabase ranked pilot only after reviewing its migrations, RLS and test status. Add authenticated owner-scoped learner progress, membership entitlements, practice sessions, attempt/result authorization and account deletion/export. No service keys in frontend. Server-authoritative deadlines, scoring and answer release for ranked tests.
5. **Razorpay sandbox**: server creates an INR order from a server-controlled plan/price and authenticated identity. Verify checkout signature on server, validate raw-body signed webhook, match stored order/user/amount/currency and confirm captured payment before granting entitlement. Idempotent event/payment processing in a DB transaction; handle retry/replay, failure, duplicate charge, refunds, revocation/expiry and reconciliation. Reject client-supplied entitlements, no browser secret. Use test-mode credentials only with owner-authorized secrets. No real charges in this phase.
6. **Pilot**: initially free existing resources + optional new premium study features. Proposed pricing, not live: ₹299 six-month exam pass and ₹499 one-year exam pass; consider an all-exam pass later based on real catalog and willingness to pay. Show clear tax-inclusive/exclusive total, duration, access, expiry and refund terms at checkout. Avoid automatic renewal initially. Complete private support, legal review, merchant activation and data protection checks first; then pilot with actual users. Measure active/returning learners, completed mocks, conversion, refunds and acquisition cost rather than assuming sales.
7. **SEO and acquisition**: index public family/exam/subject/chapter pages with useful descriptions and real content; generate sitemap and robots after stable domain selection, semantic canonical URLs and redirects, Search Console, mobile performance and accessibility. Build free daily practice, free weekly mocks and student referrals; nursing college/SSC coaching partnerships and educational Shorts. No copied restricted questions, misleading affiliation or fabricated results.

### Cost estimate (planning only)

Cloudflare Workers offers a free tier and a paid minimum of $5/month; Supabase has a free tier and Pro starts at $25/month. With domain, email/monitoring, usage, taxes and exchange rates, ₹3,000–6,000/month is a preliminary budget for initial production, not an approved bill or quote. Payment fees, professional services and marketing are additional. Start development with no spend and request approval before any paid provisioning or live payment activation.

### Sources

- GitHub Pages usage: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- Razorpay onboarding: https://razorpay.com/blog/minimum-documents-payment-gateway-onboarding-india/
- Razorpay checkout: https://razorpay.com/docs/payments/payment-gateway/web-integration/standard/integration-steps
- Government consumer protection rules: https://consumeraffairs.gov.in/public/upload/files/E%20commerce%20rules_1732703966.pdf
- DPDP Rules 2025 notification: https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf
- Cloudflare Workers pricing: https://developers.cloudflare.com/workers/platform/pricing/
- Supabase pricing: https://supabase.com/pricing

## Release checklist

- No edits to nursing source content, IDs, workflow files, automation configuration or other PR branches.
- Confirm all migrated source JavaScript files match the approved SSC build; no secret config or ranked answer keys.
- Check the real family switch, SSC profile/subject/chapter/topic selector, mock/PYQ page, policy routes and mobile overflow. Existing nursing unit suites and syntax checks; full existing PR CI must pass before merge and Pages production verification.
- Require a fresh exact-head CI result and coordinate active UI PR #232. Do not force-push or merge on stale/failing checks. Verify live URL, SSC practice selection and privacy/terms pages after main deploy, and preserve exact nursing inventory metrics.
