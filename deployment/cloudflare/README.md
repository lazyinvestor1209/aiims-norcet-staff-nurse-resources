# GovPrep Cloudflare preview and cutover runbook

Status: repository-side preview preparation only, no connected Cloudflare project, no paid services, no DNS changes. Baseline audited at `34eed39e4c434cd2e87edc790308588a688b6186` on 2026-12-26.

## Audit and design

- Public GitHub repository; current GitHub Pages workflow publishes `website/`. Three existing GitHub Actions workflows and the separately managed authoring jobs are left unchanged. PRs #359, #381, #382, #383, #384 and #275 include overlapping app/build work, so this migration only adds isolated files.
- Existing Python/Node builder makes the same-origin Chapters Markdown snapshot, media cache, catalog and inventory from the checkout. The app uses relative URLs and query-parameter routes; no framework rewrite or React rebuild is necessary (the studio bundle is tracked).
- Baseline Git tree: 3817 entries, 2504 chapter Markdown blobs (not question counts); largest tracked blob 359195 bytes. A fresh complete candidate must still pass final output size and count limits. The packager preserves runtime assets byte-for-byte, including future generated JSON indexes and nested exam app assets. It excludes build/test code, internal dotfiles and non-cache operational Markdown. Do not expand its public asset allowlist to private material.
- No changes to Chapter/Mock/Draft files, parser, grades, identifiers, question counts, localStorage, routes, video, challenge, existing smoke scripts or Pages workflow. Public question data is still public on GitHub and in the built artifact. Neither moving hosts nor adding login secures previously published question content. New premium content requires a separate PRIVATE source, server-side authorization and no public artifact/answer key leakage.
- Existing learner history is browser-origin scoped. GitHub Pages and Cloudflare/custom domains cannot access each other's localStorage. Keep existing site and all local data intact. Do not announce a cutover before a separately reviewed, opt-in export/import (with matching keys, IDs, fingerprints, backup and conflict behavior) or a clear choice to start fresh. Do not auto-sync or transfer private learner data. The optional Supabase schema in ../supabase is not wired to the site.

## Preview on free Cloudflare Pages

1. Wait for the candidate PR regression and the new build-only packaging check to pass. Reconcile with latest main, especially content/index changes. Never disable existing checks.
2. In Cloudflare, Workers & Pages -> Pages -> import existing Git repository. Grant access only to this repository. Choose Free plan, no domain purchase, no paid add-ons. Create a test project, e.g. govprep-preview (name availability unverified). Select this PR's branch initially, not main. Disable automatic production builds while evaluating; use manual or branch previews. Do not expose learner data or credentials.
3. Framework preset: None. Root: repository root. Build command: `python3 deployment/cloudflare/build.py`. Build output: `deployment/cloudflare/public`. Node 22 and Python 3 (use supported build-image versions; the builder has no additional npm install). Keep Cloudflare's build working directory as the repo root. No environment secrets needed. Never publish the repo root or the deployment directory itself.
4. Local equivalent in a fresh checkout: `python3 deployment/cloudflare/test_build.py`, then `python3 deployment/cloudflare/build.py`. Output includes a Cloudflare-only 404 so an absent question source cannot silently resolve to the application shell. Headers mark this preview noindex, set nosniff/referrer policy and revalidate key data. Remove X-Robots-Tag noindex only in a separate reviewed production configuration when search indexing is wanted. Cloudflare limits: at most 20,000 files on Free, 25 MiB per asset. No Workers or Functions needed for the static preview. No billing upgrade implied.
5. Compare exact sourceCommit and all existing inventory/category totals to the candidate's canonical build, not a potentially newer main or production deployment. Test Home, Library, reader, source links, chapter/section, MCQ/mocks/PYQ, video, timer, review, saved data, history and desktop/mobile. Check arbitrary missing /source-cache/...md responds 404, /about.html links resolve, asset MIME types and noindex are correct. Run the existing `website/published-smoke.py` with `SITE_URL` set to the new preview and its exact generated verification snapshot from website/. Use synthetic learner data only. The earlier Pages build and published smoke must remain operational.
6. After successful preview, review privacy and actual domain/production readiness; approve cutover separately. Reconfigure production branch only after reviewing newest main/CI. Domain and DNS require explicit owner approval. Do not replace existing GitHub Pages while preview is unverified. Re-enable indexing only after production domain, canonical URLs and privacy requirements are ready. Rollback: keep old URL operational, revert new DNS only if it was configured, and select last known-good Cloudflare deployment; do not delete data or alter GitHub Pages workflow.

## Costs and references

Static Pages Free is sufficient for this preview within service limits. Supabase is optional and unconfigured; its Free tier has resource limits and pauses inactivity, Pro has a base fee. No domain or payments needed for this step. Do not activate paid plans or add-ons. Review quotas before real student launch.

- https://developers.cloudflare.com/pages/configuration/build-configuration/
- https://developers.cloudflare.com/pages/platform/limits/
- https://developers.cloudflare.com/pages/configuration/serving-pages/
- https://developers.cloudflare.com/pages/configuration/headers/
- https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features

GitHub Pages is suitable for the existing free educational site, not commercial SaaS hosting under GitHub's terms.
