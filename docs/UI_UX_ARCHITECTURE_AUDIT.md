# JustMockAI learner interface audit

Baseline aaae7b0. The clean main checkout had 5,303 files. Reviewed the website, Studio sources, exam adapters, deployment code, CI, active PR list and the January 2 mobile production views of /, /ssc/, /railway/ and /norcet/mock-tests/. Content, social automation and held account work are outside this change.

## Architecture and page inventory

- Python and Node build native HTML, metrics, manifests and question indices. Browser scripts use DOM factories and native history, with React 19.3.1, Lucide and Motion in the esbuild Studio enhancement. No Next.js router, Tailwind pipeline or site-wide TS compiler. Keep static rendering and JSDoc for browser contracts. An App Router or Radix/shadcn migration would duplicate routing and client state without removing the requirement for offline HTML and exact historic URLs.
- index/app and exam-nursing-shell own Nursing home, library, chapter folders, study documents, videos, practice, PYQs, metrics, saved and resume. study-routes translates legacy bookmarks. quiz, timing, progress, study-streak and learning-insights own answers, results and personal summaries. master-entry/master-series and weekly-competition cover full papers and events.
- exams/exam-workspace owns the chooser and family surfaces. exam-registry owns preferences and links. exam-ssc-workspace, ssc-reader, SSC and Railway source adapters resolve reviewed catalogs and bilingual papers. test-series-catalog lists groups, exam-instructions owns individual paper frames, dialogs, simulator controls and difficulty. practice-schedule owns release windows. Preserve localStorage keys, guest and backup workflows. No generally available account/profile route to redesign.
- about, contact, disclaimer, editorial, privacy, terms, study backup and the deployment 404 are separate documents. Python builders generate chapter, series, launch and progress paths. Cloudflare controls public allowlists, redirects, noindex, sitemap, Open Graph, Twitter and Organization/WebSite/page graphs. Check the final artifact, since source HTML alone is incomplete. Keep private results, aliases and unreleased papers out of search. No demonstrated need for pagination, Course, Article or FAQ markup.
- styles, ambient, studio, design-system, theme presets and compact/feature sheets cascade over one another. System fonts avoid an external font request. Sized local illustrations are available. The tracked Studio bundle is about 361 KB raw. Keep the manifest loading path, lazy diagrams and asset fingerprints. Avoid new runtime dependencies or a second hydration pass.
- PR gates include provenance, catalog generation, JS tests, Studio rebuild, native routes and browser regression. Cross-exam CI checks generated pages against base CSS. Cloudflare staging applies additional SEO and presentation checks. Release and live Lighthouse are independent of local validation.

## Findings and order

**P0** No confirmed broken production path in the sample. Treat saved-attempt identity, original question data, release locks, camera consent, timer, return links and scoring as release blockers if they regress. Shallow checkout failed the holiday proof. Fetch history before building.

**P1** NORCET, SSC and Railway independently create sections, filter counts, empty states and jump controls around the same card. Railway puts its sole filter after the list. SSC nests paper h2 under section h2. NORCET can show a past-only empty message even with live matches. Preserve active-first ordering and use one configurable listing with optional schedule phases and adapter-owned actions. Label repeated cards and associate counts with visible headings.

**P1** At 390px SSC has a tall track list above daily study, Railway uses a short banner and large repeated workspace links, and Nursing live cards have multiple competing red outlines. Chooser grammar breaks at one paper. Unify surface, spacing, typography, control, focus, motion and elevation tokens. Test wrapped titles, keyboard focus, narrow filter widths, fixed navigation, dialog scrolling, reduced motion and dark themes.

**P2** Breadcrumb graphs cover selected catalogs but omit family roots. Reuse canonical destinations. Keep social metadata and existing eligibility policy. Verify mobile overflow and layout stability on actual generated pages. Local timings cannot establish field LCP, CLS or INP.

## Implementation and extension guide

1. The audit above covers the baseline. No exam bank, scoring, camera, storage or route identity changes are part of this branch.
2. Shared tokens live in website/design-system.css. The shared study, personal, library and exam selectors inherit each preset. Practice schedule styles use intrinsic widths for simultaneous live cards. The startup icon remains centered while the resource list has its own decorative loading placeholder.
3. website/exam-instructions.js exports seriesCard for all full papers and manifestCard for SSC and Railway launch links. These use real metadata, an accessible article name and the reviewed six-bar badge. Unavailable papers have no launch link. Keep chapter resource tiles and grouped series distinct from individual papers.
4. For another reviewed series, use the exam registry and existing manifest/profile adapter. Supply examPageTemplate with a host, a groups object and a render callback. Pass schedule partitions for live/upcoming/past or available for non-windowed releases. Return a card or null for a rejected route. Only admitted cards count. Overview, tools and history are native nodes so the engine keeps ownership of event handlers. New scoring rules or new families still require reviewed data, routes, an engine adapter and public index policy approval.
5. master-series.js supplies Nursing active/archive context. exam-ssc-workspace.js supplies the SSC release calendar. exam-workspace.js supplies unwindowed Railway papers. Archive history remains outside public filtering. All three retain native result links.
6. The chooser links directly to the series directory. Exam workspace links can be configured in exam-registry.js. Existing backup, guest access, result and study workflows remain in place.
7. deployment/cloudflare/seo.py builds exam breadcrumbs from canonical parents. No extra indexable routes. Combined changed JS files gzip 530 bytes smaller, CSS 1,416 bytes larger than aaae7b0, measured individually with Python gzip. No new runtime dependency. This is a file-size comparison, not a field performance study.
8. Run website/build-site-data.py with full Git history, then website/exam-catalog-smoke.py with Playwright Chromium. CROSS_EXAM_SCREENSHOTS selects output. Cross-exam CI collects eight widths and the existing exam-runner checks. Use deployment/cloudflare/build_sarkaripe.py from a clean checkout for the production candidate.

## Browser captures

These use generated routes and empty learner profiles. Release windows and counts reflect capture time. CI regenerates comparisons on the pull request.

![Exam chooser on desktop](ui-review/chooser-1366.png)

| NORCET in dark mode | SSC | Railway |
| --- | --- | --- |
| ![NORCET listing](ui-review/norcet-series-dark.png) | ![SSC listing](ui-review/ssc-series-390.png) | ![Railway listing](ui-review/railway-series-390.png) |
