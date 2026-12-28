# SarkariPe Nursing — AdSense readiness checkpoint (2026-12-27)

Scope: public website technical readiness only. No new questions, changes to learner identities, automations, deployment settings, payment setup or activation. Base: 213c3116f40493b2af81f785c789788a3551fe65.

## Observed production before changes
- Homepage and privacy returned HTTP 200 (privacy.html redirects to /privacy); both response headers included X-Robots-Tag: noindex. Cloudflare preview deployments use noindex by default; determine why it is present on the canonical production host. The host-scoped Pages headers are installed in deployment/cloudflare/_headers (the packager ignores website/_headers); the legacy environment opt-in no longer strips preview or raw-cache noindex globally. These are a code-side remediation, not proof that Cloudflare's live rule has changed.
- robots.txt returned Cloudflare content-signal notice; sitemap.xml and ads.txt returned 404. No fake publisher ID or ad code added.
- About, Editorial, Privacy, Terms, Contact already exist; retain public links and approved support routes. Privacy describes local study records and actual hosting; added conditional advertising disclosures, not an assertion that AdSense is active.
- Homepage links include interactive Library and mock series. The new static directory gives crawlers real chapter hrefs without JS; sitemap includes only public study and policy destinations. No private learner history URLs or raw Markdown in the sitemap. Raw source cache remains accessible to the reader but is marked noindex on the production host.

## Before submission (owner approval required)
1. Verify green PR CI and actual Cloudflare production output; check the canonical host lacks noindex on /, /study-directory, /about, /privacy and chapter query URLs. Verify preview hosts remain noindex. If production noindex persists, inspect Cloudflare Pages production branch, response-header transform rules and managed crawler settings; do not disable noindex on previews. Check sitemap and robots return 200 and XML includes valid public URLs. Submit sitemap in Search Console after owner verification.
2. Confirm AdSense accepts sarkaripe.pages.dev in the site-add dialog; no custom domain purchase needed unless the owner chooses it or platform eligibility blocks the address. Do not submit the application without the owner's approval.
3. Review representative original MCQs and explanations, copyright/provenance of previous-paper/external/imported content and images, and low-value or empty pages. Do not treat quantity or this technical change as Google policy approval. Do not monetize material without necessary rights. Keep ads off unsupported or empty screens, personal dashboards, quiz sessions, answer options, timers, Next/Previous and other interactive controls. Do not encourage clicks or use paid/bot traffic.
4. With actual approved publisher configuration, add exact Google verification markup or ads.txt record (publisher ID supplied by owner), validate root ads.txt and correct encoding, then request review only when authorized. No placeholders published as ads.txt. Keep ad scripts disabled until privacy and consent are ready.
5. Implement region-appropriate consent, including Google-certified CMP for applicable EEA/UK/Swiss ads, update disclosures to reflect actual activated services, and test withdrawal. Keep local learner answer, score, backup and medical details out of advertising and analytics events. Cloudflare Analytics and GA4 remain separate owner-configured tasks; never claim actual traffic without dashboard evidence.
6. Confirm all automations and both deployment workflows are unchanged; record exact committed and deployed SHA and check Home, Library, mock series, policy routes, mobile and desktop before reporting readiness.

## Free search and analytics setup (inactive until configured)
- Search Console: select URL-prefix property `https://sarkaripe.pages.dev/` (not the shared pages.dev domain). Verify with the exact owner-provided HTML file or meta tag, retain it on canonical production, then submit `https://sarkaripe.pages.dev/sitemap.xml` and inspect Home and chapter URLs. Never fabricate verification tokens.
- Cloudflare Web Analytics: in Workers & Pages, open sarkaripe > Metrics > Web Analytics > Enable. Cloudflare injects its beacon on the next deployment. Verify the configured site, real pageviews and visits in Web Analytics, and update privacy to reflect activation. No paid add-on required. Never treat requests or visits as exact distinct human users.
- GA4 optional: create/select a property in Google Analytics, add a web stream for the canonical URL, copy the exact G- measurement ID, configure consent and privacy first, then add a production-host-only tag with no advertising personalization or learner identifiers. Keep disabled until the owner supplies the actual property and consent choice. Do not transmit raw question text, answers, scores, health details, local storage, user identifiers, backups or sensitive URL parameters.
- Proposed coarse, non-identifying events after consent: practice_start, practice_complete, mock_start, mock_complete, chapter_open. Only approved static category/chapter identifiers and coarse format enums; no free-text, question-level answers, scores or unique learner IDs. Avoid duplicate events on rendering/refresh; test in GA4 DebugView and Realtime using synthetic interactions. Disable automatic outbound/form/search collection unless explicitly reviewed. Do not alter question scoring, timers, learner progress, or automations.
- Search Console and analytics are separate from the AdSense application. Do not request AdSense review or spend money without approval.

## Official references
- https://support.google.com/webmasters/answer/10432366
- https://developers.cloudflare.com/pages/how-to/web-analytics/
- https://support.google.com/analytics/answer/14183469
- https://support.google.com/analytics/answer/9539598
- https://support.google.com/adsense/answer/9724
- https://support.google.com/adsense/answer/7299563
- https://support.google.com/publisherpolicies/answer/10437794
- https://support.google.com/adsense/answer/1346295
- https://support.google.com/adsense/answer/13554116
- https://developers.google.com/search/docs/crawling-indexing/block-indexing
- https://developers.cloudflare.com/pages/configuration/headers/
- https://developers.cloudflare.com/pages/configuration/preview-deployments/
