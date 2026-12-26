# Cloudflare Workers build repair and preview-only verification

This repository has two separate Cloudflare services: the previously prepared Pages project `govprep-preview` (#386), and the Workers Builds Git integration for `aiims-norcet-staff-nurse-resources` which is reporting failed PR builds. Do not replace, delete, or reconfigure the existing Pages project as part of this fix.

The latest reported Workers failure (PR #415, build `1656be41-40d7-4be9-baf7-372a1f0bc920`) has an account-only log. Main lacked a root Wrangler configuration and did not contain the Cloudflare packager. Cloudflare documents a missing root config as a common cause of missing-entry-point errors. This is a verified repository defect but not a certified diagnosis of that particular private build log.

The new `wrangler.jsonc` names the existing Worker and defines a **static assets-only** deployment with the exact existing isolated #386 Pages packager as its custom build. The packager calls the canonical site builder (Python 3 + Node), checks the checkout SHA, only publishes allowlisted generated website assets, keeps existing history untouched, validates free-plan size limits, and adds noindex and a real 404. No Worker server script, database/bindings, secret, custom domain, DNS route, cron, paid plan, runtime API or live traffic migration is added. The previously supplied successful manual deployment log confirms `workers_dev` and preview URLs are enabled; its current canonical `workers.dev` home is HTTP 200, but `study-metrics.json` is HTTP 404. The configuration preserves both existing settings (`workers_dev: true`, `preview_urls: true`) rather than disabling the existing canonical endpoint on a future separately approved deployment. This does not promote a deployment or introduce a DNS/custom route. Do not merge while automatic production promotion or custom routes remain unknown.

## Account-side checks (before any main merge)

1. In **Workers & Pages > aiims-norcet-staff-nurse-resources > Settings > Builds**, inspect the exact failed build's first actual error. Confirm the configured root directory is repository root, and that no stale deploy command names an unrelated entry or directory. Confirm no custom-domain route or active production dependency and preserve the observed canonical workers.dev route. Do not alter existing routing.
2. Keep the already-working **Pages > govprep-preview** project separate. Its Pages deployment uses build command `python3 deployment/cloudflare/build.py`, output directory `deployment/cloudflare/public`, framework None. The existing pinned branch and Pages root must stay intact. If main preview automatic builds are desired, configure Pages branch control to custom preview branch `main` only and turn off automatic production-branch builds; never switch its production branch during preview evaluation.
3. For the Worker candidate, use a non-production PR branch preview. Wrangler's own custom build already runs the Python command; the dashboard can keep Build command empty (avoid redundant generation). Preview command: the service's supported `npx wrangler preview` (or existing version-preview command `npx wrangler versions upload` if configured and supported by that service). Node and Python must be available. **Do not** run a production `wrangler deploy`, enable routes or purchase services. Before merging main, verify its Worker production branch does not automatically activate a deployment, or change its reviewed deploy command to upload a version without promotion when supported. Coordinate account changes with the owner; no account edits occurred in this PR.
4. For an isolated Worker preview, verify the bot returns a successful preview URL, fetch its exact `study-metrics.json` `sourceCommit`, and confirm catalog, title/source reports, index manifest, representative source Markdown and all required runtime assets match the same candidate build. A missing source path must return 404, noindex and nosniff headers must be present, and browser desktop/mobile learner navigation must work. Never assert success merely from GitHub CI. No learner history moves across hosts automatically.

## Credential-free CI verification

The build-only Actions workflow checks exact PR head, runs the existing packager test, executes Wrangler's actual dry-run deployment command with no account authentication/upload, and starts Wrangler locally (no remote execution) to check HTTP status, byte-identical generated assets, route, headers and missing-source/private-path boundaries. No existing Pages workflow or automation is changed. Local equivalent:

```sh
python3 deployment/cloudflare/test_build.py
npx --yes wrangler@4.176.1 deploy --dry-run
npx --yes wrangler@4.176.1 dev --local --ip 127.0.0.1 --port 8787
# In another terminal:
python3 deployment/cloudflare/workers_preview_smoke.py
```

Official documentation: [Workers Builds troubleshooting](https://developers.cloudflare.com/workers/ci-cd/builds/troubleshoot/), [Build configuration](https://developers.cloudflare.com/workers/ci-cd/builds/configuration/), [Static Assets](https://developers.cloudflare.com/workers/static-assets/), [Headers](https://developers.cloudflare.com/workers/static-assets/headers/), [Preview/version URLs](https://developers.cloudflare.com/workers/versions-and-deployments/version-urls/), [Free limits](https://developers.cloudflare.com/workers/platform/limits/) and [Pages branch controls](https://developers.cloudflare.com/pages/configuration/branch-build-controls/).

Merge only after the exact-head CI and owner-reviewed account/build branch settings are satisfactory. GitHub Pages remains the live site.
