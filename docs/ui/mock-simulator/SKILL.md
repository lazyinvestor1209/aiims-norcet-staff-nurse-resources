# SarkariPe shared mock simulator and test-series design rules

Apply these rules when adding Nursing, SSC or a future exam. The current exam-specific engines remain responsible for timers, questions, attempts, mark schemes, eligibility and storage; never duplicate or rewrite those to achieve visual parity.

## Shared test-series cards

- Use the existing exam-family discovery model (`SarkariPeTestCatalog`) for published families/series. No new family-specific visual catalog forks. Keep public/static HTML content crawlable and use the same token vocabulary; never require a JavaScript exam session to read static SEO material.
- A published paper uses the shared `SarkariPeExamInstructions.seriesCard({title,meta,state,running,headingTag,className,actionsClass})` frame. Put its verified exam-specific actions in the returned `actions` container and append it once; retain each exam's actual history and eligibility labels.
- Use `seriesGrid()` / shared `.exam-series-grid`, `.exam-series-card`, `.exam-series-card-heading`, `.exam-series-card-title`, `.exam-series-card-meta`, `.exam-series-card-actions`. The CSS lives in `website/exam-instructions.css`. Static markup may use the same classes without JS. Use the shared `--paper`, `--line`, `--ink`, `--muted`, `--ds-action`, `--panel-radius` and focus tokens. Do not create a separate exam palette.
- Compact cards, truthful counts, one mode explanation in shared instructions rather than repeating on every card. Keep touch targets at least 44px, keyboard focus visible, subtle desktop lift/surface feedback, touch feedback and reduced-motion support. Preserve featured, archived and history actions; do not fake availability or results.

## Shared active simulator

- Two-step general and paper-specific instructions, then an explicit Ready action. Only now start the existing timer; no attempt/timer mutations on opening or cancelling instructions.
- `decorateSimulator(shell,header,question,palette)` connects engine-owned DOM nodes to the shared styling contract (`.exam-simulator-shell`, `.exam-simulator-header`, `.exam-simulator-question`, `.exam-simulator-palette`). Keep existing IDs, answer events and scoring independent. Use the shared 850px simulator breakpoint and 220–290px palette column: desktop left question and right navigator. Below 850px: question above a labeled collapsible navigator with at least 44px numbered targets; keyboard accessible summary and visible focus. `paletteDisclosure()` supplies the common open-by-default Details/Summary control.
- Start or resume an active mock in CSS focus mode; hide unrelated header and footer only during active focus. Exit/Enter focus and Escape restore site chrome, never submit, pause or alter the timer. Native browser fullscreen is optional and only requested on an explicit button click; denial is harmless, never trap the learner. Save and leave remains available. Return to normal shell on results, errors or navigation. Preserve bfcache return and exact timer/resume logic.
- Strict simulation keeps the actual official exam profile and section restrictions; flexible practice offers free navigation and explicit pause where existing exam logic permits. Do not relax strict rules, silently alter time, merge attempts or fabricate an official rank. Keep result review and scoring history compatible.
- Default Guest identity is a neutral local SVG person avatar, not a real photo or inferred identity. Optional camera only after click and the browser's consent prompt: video only, no audio, no upload, recording, recognition, monitoring, proctoring, screenshots or persistence. Clearly state practice-only, no recording/upload. Denial or unsupported camera must keep the avatar and all exam functions. Stop every track on pause, visibility loss, leaving focus, pagehide, result/error and disposal; discard late permissions. Camera is never required to start or finish.

## Release checks

- Use synthetic attempts/fake media permissions only. Test desktop and mobile with strict and flexible mocks, focus exit/Escape, palette collapse/reopen, camera permission denial and late grant, pause/resume, no overflow, storage isolation, original question counts, navigation, result review and keyboard focus.
- Keep the existing website CI and browser integration green, update stale cache asset versions together, independently review current branch and production preview before publication. Keep source questions, public SEO/monetization and unrelated social workflows unchanged.
