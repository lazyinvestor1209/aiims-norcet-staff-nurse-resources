# Public study page layout and SEO rules

These rules apply to native public Nursing and SSC study guides, and future exam guide generators. The existing interactive exam workspace and study state are not replaced by static guides.

## Layout contract

- Keep the established SarkariPe logo, font, blue action color, text/background tokens and policy footer. Reuse the policy shell (`policy-header`, `policy-main`, `policy-article`) with the scoped `public-study-page` refinement.
- Use `public-study-grid` and `public-study-card` for a directory, chapter links and lists of real published mock tests. Each card has one accessible navigation link, consistent inner spacing, text wrapping and optional actual count/duration metadata.
- Mobile grids must reduce to one column when needed. Check 320px, 390px and 1440px for overflow, readable text, aligned margins, 44px minimum interactive targets, keyboard focus, hover lift on pointer devices, touch feedback and reduced-motion support. Do not add scroll-triggered animations or hover-only controls.
- Use `study-example` and a native details/summary element for examples. Include full question, options and explanation; don't force learners to use JavaScript to read the page. The interactive workspace remains available for score tracking.
- Do not introduce styling changes to the existing Nursing/SSC applications through these public templates.

## Publication gate

1. Every listed native landing has a stable descriptive URL, one H1 and title, unique honest description, exactly one canonical, real internal links, and substantial individually reviewed value. Provide actual concepts, revision advice, mistakes and reviewed original sample questions instead of keyword-stuffed pages.
2. Generate counts from validated active inventory, not marketing claims. No draft, placeholder, archived paper, hidden answer, private record or unsupported exam coverage may appear as a public offer. Never copy unofficial previous-year papers or claim official affiliation.
3. Validate visible original answers and source claims. Only approved primary source URLs are exposed; source-cache and internal evidence paths are not public landing links. Record the exact sample identifier, not a duplicate new question.
4. Sitemap entries and canonical-host header exceptions must match exact public paths. Keep preview hosts and private/personal workspace routes noindex. Preserve existing URL and progress compatibility.
5. Build from a clean checkout, run catalog and HTML/metadata tests, including idempotence and link checks, and inspect a candidate in desktop and mobile browsers. Do not mark production as verified until the exact deployed revision and its HTTP headers are checked.
6. Maintain About, Editorial policy, Privacy, Terms and Contact as truthful, visible pages. Keep current ads/analytics state accurate; do not install advertising or new tracking, request approval, or spend funds as part of a static guide build. Actual AdSense eligibility and approval are determined by Google; no internal review, ranking promise or fixed article-count formula is a guarantee.

Official guidance reviewed:
- https://support.google.com/adsense/answer/7299563
- https://support.google.com/adsense/answer/48182
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/essentials/technical
- https://developers.google.com/search/docs/fundamentals/seo-starter-guide
