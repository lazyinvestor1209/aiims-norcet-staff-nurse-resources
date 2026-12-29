# SarkariPe shared exam workspace UI contract

## Goal
Keep Nursing, SSC and future exam workspaces recognizably identical in layout rhythm, typography, theme, padding, labels and interactions. Preserve the approved Nursing interface; adapt real exam data instead of creating a new design for every family. This contract applies to interactive workspaces and informs native SEO landing pages. It is not a request to restyle existing unrelated pages.

## Use the existing design system
- Keep the site-wide theme presets and tokens: `--paper`, `--ink`, `--muted`, `--line`, `--accent`, `--bg`, `--panel-gutter`, `--panel-radius`, `--layout-gap`, `--ds-action`, `--ds-radius`, and `--ds-focus`. Do not invent per-exam colors, fonts, shadows, or repeated hard-coded padding.
- Reuse `styles.css`, `ambient.css`, `studio.css`, `design-system.css` and `card-feedback.css`. Shared exam-shell refinements belong in the scoped `exam-switcher.css`; only genuinely exam-specific behavior belongs in that exam's stylesheet. Native public SEO pages may use the existing tokens and an appropriate shared static-page stylesheet without importing unnecessary interactive runtime.
- Align headings and content to the same page gutter. In a bordered header, provide visible inner padding; never attach heading text directly to the card edge. Keep label text readable, ordinary headings concise and section titles consistent.

## Shared component vocabulary and nesting
- Existing `exam-workspace.js` is the shared interactive shell. Its `heading(title, detail, options)`, `panel(title, body, options)`, `card(title, detail, url, kind, options)` and `studyArea(title, chapters, options)` are reusable factories. They generate semantic markup and existing CSS classes; do not duplicate their markup for each exam. Nursing retains its matching legacy markup.
- Use `#library` only for an actual chapter deck. Opt in to the common interactive chapter-library layout with `.exam-library-view`, `.exam-library-heading`, `.exam-library-deck` and `.exam-library-grid`. Preserve `#library-overview` for real inventory counts and `#chapters` for the deck. Do not apply this landing-page skin to a practice reader.
- Use one outer disclosure card per meaningful study area: `details.chapter-group.study-panel.study-area-panel` with a native `summary`, readable title, real count and chevron. Inside, use `.chapter-grid.exam-library-grid` and compact `article.chapter-card` with a single `.chapter` anchor, icon, chapter title, honest inventory label, and arrow. Do not make a card itself an extra action button if its title already links to a destination. Never nest interactive anchors/buttons in an anchor.
- On desktop, display a two-column chapter grid; at 700px and below, use one column with wrapping text, minimum-width safeguards and no horizontal overflow. Keep mobile tap targets comfortably usable (at least 44px for controls). Do not render two columns at narrow widths just to fit more cards.
- Keep heading labels aligned between families: `Chapters` and `Library overview`; `Staff Nurse chapter library`, `SSC chapter library`, and the corresponding real exam name for future families.
- Similar study cards and dashboard panels use `study-panel`, `chapter-card`, `stats`, `stat`, and the current shared action vocabulary. Reuse the existing semantic components rather than layering separate white cards, repeated title strips, or unrelated badges. Ordinary study/discovery views can opt into `exam-standard-view` and `exam-page-heading` to share the chapter heading gutter, compact responsive inventory stats, and the existing design-system action face. Do not apply this opt-in to active mock or practice readers.
- Mock/test-series discovery and simulator shells have their own shared component contract. Reuse that contract for every exam rather than applying chapter-library styles to an active mock.

## Interaction and accessibility
- Preserve keyboard focus visibility, native disclosure toggling, touch highlight, and the restrained existing hover feedback. Maintain reduced-motion support. Do not add hover-only actions, aggressive animations, extra scroll traps, or controls that obscure the learner's content.
- Count labels must reflect published data; missing/empty resources must not imply fake availability. Preserve official exam naming and independent-platform disclaimer.
- No visual refactor may change question ids, chapter destination routes, selected answer state, storage keys, study history, scoring/timers, saved theme or saved attempt compatibility.

## Verification checklist
1. Compare the changed scope to the frozen Nursing reference, then confirm SSC and future-family variants use common primitives. A shared implementation is not permission to redesign the Nursing page.
2. Inspect actual desktop and mobile viewports, including 320px/390px and desktop. Assert heading gutter, no horizontal overflow, compact cards, readable labels, aligned counts, visible disclosure indicators and collapse/reopen.
3. Verify every published chapter link and inventory count; practice reader must still open and preserve state. Check light/dark/theme contrast, keyboard and pointer/touch interaction.
4. Keep the diff scoped. Add browser regression tests, verify exact preview and required CI, reconcile concurrent owners before merge, and verify canonical production after deploy. A screenshot, successful compilation, or preview alone is not sufficient for release.
