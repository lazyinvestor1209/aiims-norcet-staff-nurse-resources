# JustMockAI — study workspace

**Brand presentation contract:** use the exact name JustMockAI and the shared open-book/check icon. Accent AI in the common violet wordmark token (separate from the existing sky-blue icon and action controls), with contrast in light and dark themes. Keep the actual deployed origin, external community handles, legacy JS globals, local-storage keys, backup schema and published question IDs unchanged by display-only branding. The native public generators, SSC-first generic platform presentation, and SEO metadata must stay consistent with the interactive workspace.

Live website: https://priyankaverma12-rn12.github.io/aiims-norcet-staff-nurse-resources/

The website reads the public repository's main branch at runtime. The 35 chapter packages and their original Markdown, evidence labels, diagrams, answer keys and study status remain the single source of truth.

## Interface
A responsive dashboard organizes chapter cards by the eight curriculum workstreams discovered in the original index. Search and filter by study area, jump straight to theory, MCQs, mocks, PYQs and revision, or continue recent documents. Reader pages have section tabs, an outline on wider screens, and searchable resource folders. Dark/light preference, bookmarks, saved attempts and recent reading are device-local. The dashboard counts library entries and device-local activity only, not syllabus completion. Unsupported quiz formats remain in reading mode.

## Practice
The source-key parser, negative marking, countdown, expiry, saved-attempt validation and original rationale review remain in place. Question progress reflects answered questions, not score before submission. No clinical or exam provenance edits.

## Preview and verification
Serve the repository locally with `python -m http.server 8000` and open http://localhost:8000/website/. Internet access is required for live Markdown and the pinned Markdown/sanitizer libraries. Anonymous GitHub directory API requests may be rate limited. Run `node --check website/app.js`, `node --check website/quiz.js`, `node website/quiz.test.cjs`, and `python website/browser-smoke.py` after installing Playwright Chromium.

The existing Pages workflow runs the browser gate before deploying website/ from main. It checks actual source navigation, real diagram loading, scoring, hidden answers, bookmarks, timer expiry and responsive layouts. The premium UI adds search, group filtering and recent-reading checks. The previous production build passed all 35 chapter pages and the live homepage check in run 46013632909. Verify a new run before claiming the premium build is live. No other jobs or study files should change.

## Mobile-first refinement

Phone and touch layouts use 44px minimum key control targets, 52px answer rows, 16px form text, responsive resource shortcuts, and horizontally scrollable study tables. The deployment gate now checks five emulated touch viewports (320, 390, 430, 768 and 844px wide), including phone landscape and tablet, along with search, persisted theme, answer controls and timer expiry. These are emulation tests, not physical-device certification.

## Navigation and media reliability
The reader now has clickable breadcrumbs, highlighted resource tabs and an active section indicator, a collapsible page outline and a back-to-top control. Mermaid diagrams are rendered on demand using a pinned Mermaid version in strict mode and displayed as SVG images; original code remains available if a diagram fails. Same-repository GitHub/raw/root-relative image references are normalized, and local source images are copied to a static fallback cache by the deployment job. A missing source image is clearly labeled with its source link; no clinical diagram is invented. Directory browsing can fall back to a deployment-time catalog if the live anonymous API is unavailable. The catalog is a snapshot, not a replacement for live source updates.

The build scans every chapter Markdown file for inline image/link references and Mermaid fences and validates SVG XML; its `source-audit.json` lists detected missing references. This is a static scan, not a certification of every link, anchor, external URL or rendered chart. Browser tests cover a representative actual Mermaid flowchart, fallback image loading, breadcrumbs, active tabs and the existing five touch viewports. Run `python website/build-site-data.py` before local browser testing. Previous premium and touch-first deployment runs 46014579995 and 46014810067 passed. Verify the new release independently.

Catalog-aware navigation omits missing resource folders from shortcut lists. A sticky reading-location strip identifies the chapter and currently visible section; adjacent documents and parent folders are linked where catalog data is available. The browser audit additionally attempts to parse every Mermaid block and decode every staged image asset, reporting exceptions in source-audit.json without changing source content. Syntax parsing is not the same as fully rendering every flowchart.

## Dedicated results and review

Submitting manually opens an accessible confirmation dialog, then a dedicated results screen. Timer expiry submits automatically. Results show net marks and percentage (net marks divided by scoreable questions), correct/incorrect/unanswered counts and accuracy among attempted questions. Review filters and eight-question pagination display each original question, the learner's selected option, correct answer and original extracted GitHub explanation without rewriting it. Finished results and in-progress attempts remain device-local and use source-signature validation. Returning to reading retains the saved result; replacing it requires confirmation. The results URL can reopen a saved result on the same browser. Automated tests check the source explanation text, score, filters, pagination, reload and responsive timer-expiry results. Unsupported source formats remain in original reading mode.

## V6 — Simpler study workspace and metrics

Metrics are generated from the deployed Git checkout by `build-metrics.cjs` (called by `build-site-data.py`). Counts are detected A–D question occurrences by file, not certified unique originals; topic banks, mock slots, PYQ/reported adaptations, imported and embedded practice are separate. Evidence-only research files are not counted as question slots. The dashboard shows the snapshot date/commit, chapter filters, category filters and clickable topic-bank counts. Original indexes remain accessible via a disclosure, with direct resource links and search. PYQ records with recognizable four-option lists are styled as cards without rewriting questions, evidence, answers or references. Unrecognized records remain readable in original format. The phone outline is collapsed by default and expands on demand. Animation is minimal and disabled under reduced-motion preferences. No source study material changed.

## V7 — Learning feedback and consistent resource titles

The website builds a display-title catalog from each chapter document's source heading and stable path. Topic names, mock numbers, dates, and draft labels remain meaningful; counts and resource types appear as subtitles rather than filename clutter. Original file paths and Markdown are unchanged. Source headings remain available on GitHub and original heading IDs are assigned before display-title formatting. Untimed learning gives supportive feedback and original explanations only after an explicit check; timed practice still conceals answer correctness until submission. Untimed sessions do not overwrite saved timed attempts. Correct-answer feedback and high-score result animations are brief, silent, and reduced-motion-aware. Design principles: W3C WCAG headings/labels and animation from interactions; Shute (2008), Focus on Formative Feedback, DOI 10.3102/0034654307313795. Automated checks cover representative real titles, correct/incorrect feedback, original rationale access, and reduced-motion public layout.

### V7 verification repair
Fixed the collection-label fallback so valid Theory and MCQs labels survive generic-title handling. Title audit now checks every catalog record and produces title-audit.json with explicit review flags. Public verification compares that JSON to the deployment checkout. Timed milestones, one-time celebration, exact learning explanation and saved-attempt isolation have dedicated browser regression tests. Original clinical files are unchanged.

## V8 — Personal daily study routine

Daily progress, a configurable 5/10/20/30-question goal, seven-day activity, quick five-question practice and due-revision suggestions are device-local. Only checked learning questions and submitted timed answers count. Same-bank repeats count once per local calendar day, not as unique clinical questions across banks. Revision suggestions use a simple next-day interval for incorrect answers and three days for correct answers. These are pragmatic defaults, not a validated individualized spaced-repetition algorithm or mastery certification. No telemetry, public score publishing or account is introduced. Source headings, questions, answers and timed attempts are preserved. Progress labels are factual local activity, not invented priority labels. Evidence: health-professions retrieval/spacing review https://doi.org/10.1007/s10459-023-10274-3, habit formation https://doi.org/10.1080/17437199.2011.603640, progressive disclosure https://www.nngroup.com/articles/progressive-disclosure/, WCAG interaction motion https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.

## V9 — My progress

A separate device-local completion checklist tracks actual published theory resources, MCQ banks, mocks, reported PYQ practice and revision resources by chapter. Manual completion is explicit and independent of accuracy. Percent complete is completed resources divided by eligible resources. Question-slot coverage combines the checked-question count with all slots in a manually marked bank. Drafts and evidence-only indexes do not count. A bank count change requires reconfirmation. Reset per resource, chapter or all tracked chapters clears completion and question/revision coverage, while retaining daily activity history, saved attempts and bookmarks. No clinical source content is modified. Resource-level tracking does not imply completion of every subsection of a combined topic file.

### V9.1 — automatic question-bank completion

Opening a bank shows cumulative saved coverage but does not count as practice. Each checked interactive answer and submitted timed answer updates the bank's distinct question coverage. Fully supported banks automatically count as completed when every current question is checked, irrespective of score. Remaining-question practice resumes only unreviewed questions. Current question fingerprints prevent stale questions from inflating coverage after source changes. Manual completion remains available for reading-only or unsupported formats. An explicit unmark can override auto-completion; reset clears both marks and tracked answers. The global inventory is a deployed snapshot, while a loaded bank reconciles its own current source counts. Original content and saved timed results are unchanged.

### V9.2 — progress from every study route

Library chapter cards show separate inventory counts and completion bars; resource listings, recent resources, compact indexes and Metrics cards share mark-done and reset controls with the reader and Progress page. Navigation anchors and completion controls are separate. Counts use the same deployment snapshot and remain separate by category; uncounted resources do not get invented question totals. Chapter totals are not unique-question counts. Drafts and evidence-only documents retain navigation but not completion controls.

### V10 — Simple study language and immediate mistake review

All website-generated question-count labels use questions or MCQs; internal schema field names remain compatible. The original study notes are unchanged. Review mistakes offers up to five currently incorrect answers from the same bank, even before a scheduled review. A correct recheck removes the question from the mistakes list; repeated checks do not inflate daily counts. The home dashboard offers a remaining-question shortcut for the recent partly studied bank and a mistake-review shortcut when available. Weekly feedback acknowledges study days without a streak penalty. Existing progress, saved results and revision dates remain intact. Fixed the public test selector to target the search box rather than the completion checkboxes.

### V10.1 — mock counts and study labels

Mock test totals count published question-containing documents classified as Mock test (including short topic mocks). Draft fragments and plans are not additional tests. Draft sections and their question totals are shown separately. Existing inventory counts and stored progress are unchanged. Shared readable type, count and personal-status labels appear on chapter, topic, Metrics and Progress cards. No invented difficulty or priority badges; colour is supplementary to text. The existing tests verify actual counts and status changes.

### V10.2 — Today’s progress includes Mark done

The daily goal combines actual checked answers with self-reported question totals from existing dated completion marks. Per bank and local day, use the larger count instead of adding both. The home screen separately displays answers checked here and additional questions marked done. Theory-only marks count as study topics but not questions. Existing marks made today are recognized without migration; older marks do not add to today's goal. Undoing/resetting a mark removes manual credit from its dated day; real answered-question history and test results are unchanged. Home refreshes on progress events, tab visibility and returning from browser history. Internal progress keys and original study content stay intact.

### V10.3 — score-based learning feedback

Every completed learning session displays score, percentage, correct and incorrect answers and specific next-step guidance. Perfect scores and scores of at least 80% celebrate; 60–79% encourages improvement, 40–59% suggests revisiting missed concepts, and lower scores recommend more topic study and practice. These are motivational thresholds, not exam pass marks. Students can retry the exact session or its missed questions without changing saved timed results. Original explanations are available for missed questions. Timed results use the same guidance with their existing net score. Also repairs the previous daily-goal release syntax error. Reduced motion remains respected.

### V10.4 — daily 50-MCQ goal

The daily goal is fixed at 50 MCQs, replacing the old selector. Existing browser activity, marks and revision history survive the change; legacy goals normalize to 50 on read/save. The actual daily total continues beyond 50 and is shown separately from the goal bar. Motivational feedback and 10/25/40/50 milestones reflect actual study activity; weekly totals use the same counts. Daily totals combine checked questions and additional manually marked questions without counting the same bank twice in a day. Repeated questions in different banks may still overlap. No score or clinical content changes.

### V10.5 — theory topic counts

Library and home show theory totals and completed counts. Theory shortcuts, directory cards, reader tabs, chapter summaries, Metrics and Progress use the same published Theory document classification. One eligible theory document equals one topic, not a count of headings. Drafts, indexes and research notes are excluded; embedded MCQs retain their separate question count. Metrics adds a Theory filter and cards without duplicating documents already listed for embedded questions in the default view. Tests verify counts, exact destinations and live completion changes. Existing question and progress data stay compatible.

### V11 — coordinated page-wise usability polish

Nine review areas: home/daily study, Library, chapter navigation, theory reader, MCQ practice, timed results, Metrics, Progress and mobile/accessibility. The release adds active navigation, clearable filters, real home MCQ/mock totals, saved-question search, counts on all available reader tabs, topic-list summaries, adjustable reader text, reversible focus mode, a study-mode guide, direct timed-result mistake practice, and on-demand Metrics cards. Existing study material, progress storage, keys, source explanations and test scoring are unchanged. Animations are short and disabled by reduced-motion preference. The public browser regression covers active navigation, lazy metrics, filters, reading preferences and focus mode on desktop and mobile. No claim of independent manual review of every clinical document.

### V11.1 — review and navigation hardening

Preserve historical named-anchor behavior from PR #8 without merging its content edits. Saved questions now have a dedicated single-question practice action, while the original reading link remains available. Progress, bookmark labels and theme changes synchronize across same-origin browser tabs. Revision recommendations ignore obsolete question fingerprints. Source loading failures offer retry and original-material links. Existing learner data, timed attempts, content, and scheduled publishing jobs are unchanged. Public browser checks exercise these changes and dark/reduced-motion behavior.


### Weak topics, past scores and learning difficulty

Home performance lists weak study banks below 60% latest graded accuracy after at least five distinct graded question fingerprints. Open a weak bank directly for its previously incorrect questions (or the bank if those questions no longer match). Combined topic banks and mocks remain bank-level, not inferred subtopics. Completed timed and learning scores are archived separately on the same browser, with idempotent timed-result recovery when a matching legacy bank is opened. Old completion dates that were never stored are unknown. Partial learning sessions still count checked answers in existing daily progress, but only completed sessions receive history scores. Retakes preserve previous score summaries; original saved result review remains the current attempt only. Difficulty counts reflect scoreable questions with explicit labels; unlabelled items are separate, and difficulty filters apply to learning and quick practice, not the original full timed exam. Existing learner keys, bookmarks, reset semantics and source signatures are unchanged. No account, telemetry or public score storage is introduced.

The home Weak topics / study banks and Past MCQ & mock test results panels start collapsed on every page load, with bank/result counts visible in their summaries. Expanded cards display compact, theme-aware score/accuracy and correct, incorrect and unanswered labels; opening and closing panels does not modify learner records.

### Quiet Study — ambient visual system (December 2026)

The website uses an original editorial learning-workspace theme rather than a colorful category dashboard. Warm ivory, charcoal text, muted eucalyptus actions, and quiet paper panels in light mode are mirrored by a low-glare evergreen charcoal dark mode. The welcome area is the only decorative ambient gradient. Chapters and resource cards share a neutral surface; color remains meaningful in selected controls, completion, correct/incorrect answers, difficulty, evidence labels, video icons, and the inventory chart. A two-column chapter layout on wide displays and existing stacked mobile disclosures preserve readable titles and touch targets.

Research informing the design:
- [NN/g: Aesthetic and minimalist design](https://www.nngroup.com/articles/aesthetic-minimalist-design/) — remove visual noise, not useful information.
- [NN/g: Visual hierarchy](https://www.nngroup.com/articles/visual-hierarchy-ux-definition/) and [progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/) — use scale and grouping, keep the common task visible, keep advanced functionality available.
- [Material Design color roles](https://m3.material.io/styles/color/the-color-system/) — separate surfaces, primary actions and semantic feedback.
- [WCAG 2.2 text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum) — target at least 4.5:1 for normal text; preserve focus outlines, labels and accessible interaction sizes.

The last-loaded `ambient.css` owns presentation only. Do not modify question banks, route contracts, local storage, grading, video completion, or deployment behavior for theme-only changes. Existing browser checks enforce flat paper cards, compact layouts, no horizontal overflow, and intact functional behavior.

## V14 — Study Studio React shell

A new responsive application frame replaces the crowded top-only navigation. Desktop uses a collapsible rail; tablets use an icon rail; mobile uses five thumb-accessible bottom destinations with a small top bar. The Home primary action resolves to the existing real next/quick practice session and Daily study precedes analytics. The command search opens with Ctrl/Cmd+K and can route a query into the actual chapter filter. Routes and legacy hash links, the HTML content region, original Markdown, question IDs, scoring, saved attempts, video links, progress, bookmarks and localStorage keys are preserved.

The actual React components live in `ui/studio/src.jsx` with pinned package dependencies. Build from the repository root with `cd ui/studio && npm ci && npm run build`. The self-hosted production IIFE and third-party license notices are checked in as `website/studio.js` and `website/studio.js.LEGAL.txt`; GitHub Pages needs no runtime CDN for React or Motion. The old static markup is a fallback. React mounts synchronously before the existing deferred data engine binds IDs, keeping all learner state and parsing compatible. The new design token and responsive layer is `website/studio.css`. Motion powers brief modal/hero transitions; new question stems and result feedback use small native Web Animations. Reduced-motion preferences disable movement. No new paid service, tracker, account, or migration.

Design research: [Linear](https://linear.app/changelog/2024-03-20-new-linear-ui) for hierarchy and navigation; [Brilliant](https://brilliant.org/faq/) for focused daily learning; [Quizlet](https://quizlet.com/features/study-modes) for mode clarity; [Khan Academy](https://www.khanacademy.org/downloads) for structured practice; [Duolingo](https://www.duolingo.com/help/what-is-a-streak) for non-punitive habit feedback; [NN/g](https://www.nngroup.com/articles/mobile-first-not-mobile-only/) for responsive navigation; [React](https://react.dev/learn/add-react-to-an-existing-project) for incremental adoption and [Motion](https://motion.dev/docs/react-motion-config) for user-respecting animation. Original implementation; no external UI assets copied.

Existing data/clinical logic remains intentionally imperative during this first migration instead of risking a wholesale parser/storage rewrite. Existing browser tests retain functional coverage, with changed design assertions for the new navigation/order and exact public asset readback extended to both CSS layers and the React bundle.

### V15 Compact Studio (candidate)
- Original Study Studio navigation and data engine retained. The mobile/desktop density pass regularizes overview grids, card spacing, resource rows, semantic labels, buttons and filters. Local filters remain separate from global destination search.
- Active-question focus mode hides the app chrome while preserving answer choices, bookmarking, timer/session status, explanations and exit controls. Every new focused question returns to the top. Motion is limited and honors reduced-motion preferences.
- Static, crawlable About, Editorial policy, Privacy, Terms of use and Contact pages are linked in the footer. They reflect the current free, browser-local study experience; contact points to the public issue tracker rather than claiming an unsupported private email channel.
- Publisher readiness is not ad approval: confirm publisher policies, content rights and current privacy/consent obligations; review the site owner's public support contact and policy text; choose hosting suitable for a commercial service and establish a publisher account before installing ads. No tracking, ad tags, ads.txt seller ID, payments, hosting migration, or new account is introduced in V15.


## Learner continuity during hosting migration

The current study app stores learner state in origin-specific browser local storage. GitHub Pages and Cloudflare Pages have different origins; branch previews also have different origins from the canonical Pages hostname. There is no automatic transfer and no cross-origin storage access.

### Safe cutover sequence
1. Keep the current GitHub Pages deployment accessible. Deploy and verify `study-backup.html` on both the old and new canonical hosts, and confirm the same approved question catalog, release commit, assets and all practice routes (including historical banks, Mains, bookmarks, timing and Progress).
2. The permanent destination should be `https://govprep-preview.pages.dev/`, **not** `https://main.govprep-preview.pages.dev/` or a branch deployment URL. Do not redirect learners until the canonical host serves the exact current approved main snapshot.
3. Before migration, ask learners to finish or save an active timed exam and open the old origin's `study-backup.html` in the browser/profile they actually use. Explicitly download their private JSON backup. No automatic data capture or disclosure; original timers continue.
4. Open `https://govprep-preview.pages.dev/study-backup.html` in the intended browser. Choose the file, review the preview, and import compatible records. New records are added, stable-identity arrays/maps combine non-conflicting records, and differing existing records remain unchanged. Conflicting active attempts cannot both occupy one device-local key; keep the original backup and old site available to resolve the conflict. Authentication and shared competition tokens are deliberately excluded. Quota/concurrent-change checks guard against partial import.
5. Learners verify saved questions, completed attempts, recorded durations, chapter/video progress and revision history on the canonical site before relying on it. Keep the backup private. Only then consider retiring the old study UI with a prominent transition page and durable old-origin export link; do not remove the old origin/export path while learners may still need their local data.
6. Keep canonical preview and GitHub Pages health checks during transition, and retain rollback ability. No paid service, account migration, domain purchase, external leaderboard activation or site deletion is part of the backup feature.

The transfer tool is an explicit local file operation. Unit and browser regression use synthetic records only and do not collect or upload actual learner state.


### Shared resource workspace and structured question banks

Chapter overviews retain their direct study destinations, original index links, expandable study topics and anchors. Section indexes also discover active resources from the generated inventory, and defer individual progress rows until their group opens. The same compact row pattern serves individual topics, directories and My Progress.

The build emits `question-bank-cache/<original path>.json` (schema 1) from the established parser. It retains exact IDs, stems, option order, keys, rationales and rejected-heading metadata. The unified MCQ browser validates the structured bank against the existing inventory before loading it; legacy or invalid caches fall back to canonical Markdown. Individual readers retain original Markdown notes and also verify the source fingerprint. This is a presentation/data-layer migration, not a rewrite of the editorial source or learner storage. Root full-syllabus mocks retain their existing independent workflow. Generated caches must not be manually edited.
