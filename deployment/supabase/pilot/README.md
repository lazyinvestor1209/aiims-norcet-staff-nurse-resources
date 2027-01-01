# GovPrep private test-account pilot (not deployed)

The site is still anonymous and browser-local. This directory is outside `website/` and deliberately excluded from the Cloudflare packager. It is a read-only, opt-in authentication proof, not a public login page, account registration, backup sync, payment system, or question migration.

## Gate 0 — Cloudflare

Keep GitHub Pages and the original migration branch unchanged. In the Lazy Investor Cloudflare Pages project `govprep-preview`, verify Settings > Build > Branch control: production branch `govprep/cloudflare-supabase-prep-20261226`, automatic production builds disabled; custom preview branches include exactly `main`, no wildcard. If the dashboard isn't available, do not infer the switches from public URLs. The main preview and GitHub Pages can be checked through each site's `study-metrics.json`; compare sourceCommit and inventory at the same commit. Stay on the free plan and monitor the 500 monthly Pages builds.

## Gate 1 — isolated Supabase project

- Use the owner's account at https://supabase.com/dashboard; choose an existing empty disposable Free project or create one named `govprep-auth-preview` if a free slot is available. Select a suitable nearby region after inspecting available options. No billing upgrade, custom domain, paid email service or production project. Free plan limits include two active projects, 500 MB database, 50,000 MAU and inactivity pausing; quotas do not guarantee real user capacity.
- Before any schema changes, inspect project identity, billing plan and current schema/migration history. Do not modify unrelated objects. Keep public signups disabled. Create two confirmed synthetic email/password users through the Auth Users admin dashboard for this test only; do not invite real students or send test emails to third parties. Never use reused personal passwords.
- Review and apply the **existing** `../migrations/202612260001_learner_backup.sql` once in the disposable database, only if not already applied. Run `verify-configuration.sql` as an administrator: expect one table row, RLS true, both anonymous grants false, authenticated select/delete/payload insert/payload update true, owner/timestamp update false; exactly the four own-user policies in the migration, payload/version constraints, cascading account foreign key and timestamp trigger. Inspect expressions and grants; do not rely on counts alone.
- Run `../tests/learner_backup_rls.sql` only against an empty disposable database, with admin SQL privileges; rolled-back two-user tests are mandatory before allowing backup APIs. Verify anonymous access is rejected, ownership enforced and cross-user writes denied. Also test the actual API with two unrelated synthetic users before enabling any write path. Never run the fixture against a live learner database.

## Gate 2 — local, read-only SDK checks

The probe takes a project URL and modern publishable key, authenticates one pre-created test account through the official Supabase SDK, verifies the identity against the Auth service, reads only backup metadata through RLS, and signs out. It never reads or writes the JSON payload. Sessions are in memory only, no credential/token logging, no storage migration or public runtime code. The explicit acknowledgement is a safety reminder; it does not independently prove which project is disposable. Verify project identity first.

1. Run offline checks: `node --test deployment/supabase/pilot/auth-pilot.test.mjs`.
2. Copy the three JS files to a private scratch directory, outside this public repo. Use Node 22 or a supported newer LTS. Initialize a scratch npm project and install the official `@supabase/supabase-js` package with `--save-exact`; review the pinned version and lockfile and run dependency audit before using a real test project. No CDN import or global installation is needed.
3. Supply `GOVPREP_SUPABASE_URL`, `GOVPREP_SUPABASE_PUBLISHABLE_KEY`, `GOVPREP_PILOT_ACK=DISPOSABLE_TEST_PROJECT`, `GOVPREP_TEST_EMAIL`, and `GOVPREP_TEST_PASSWORD` via a private local environment; do not paste a password into chat, commit it, put it in command history or include it in a build log. Use only `sb_publishable_...` as the client key; never use secret/service-role keys. Run `node run-pilot.mjs` from that scratch directory for each confirmed synthetic user, clearing credentials afterward. Expected initial result: `{"authenticated":true,"backupExists":false}`.
4. Repeat without credentials and with a wrong password; the probe should fail generically. Do not automate repeated login attempts. The unit tests use a mocked SDK and verify control flow, not live Supabase or database security.

## Gate 3 — later feature PR (not activated here)

Add an explicitly gated account UI on the Cloudflare preview only after the two-user API isolation proof. Keep guest access working. Review exact redirect URLs (no broad wildcard), a pinned SDK bundle served locally, CSP, no token logs, verified signup and consent, abuse/rate limits, account deletion/export, and an updated privacy notice. For cross-origin progress transfer use explicit local export/import, vetted versioned allowlist and conflict detection; never automatically upload all browser storage. Don't publish test credentials or project keys in the Git repo. Never publish secret keys anywhere in static assets. Public questions and answers stay public; future private premium content requires a separate authorized backend. Payments remain out of scope.

Supabase default SMTP is intended for testing only: messages limited to team-authorized recipients and currently two per hour. For student self-serve registration, choose and approve an appropriate email delivery or OAuth provider separately; no SMTP, OAuth or SMS service is enabled by this pilot. The password pilot is for owner-created test accounts and deliberately avoids public signup and outbound email.

References: https://supabase.com/pricing ; https://supabase.com/docs/guides/auth/auth-smtp ; https://supabase.com/docs/guides/getting-started/api-keys ; https://supabase.com/docs/guides/database/postgres/row-level-security .
