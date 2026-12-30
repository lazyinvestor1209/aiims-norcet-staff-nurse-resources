# JustMockAI canonical domain release gate

Primary canonical URL: `https://www.justmockai.com`. The apex `https://justmockai.com`
and earlier `https://sarkaripe.pages.dev` remain working public aliases; do not
delete either or redirect learner sessions to a different origin.

- Use [Google Search Central's canonical guidance](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls):
  prefer a consistent self-canonical on the primary and equivalent canonical
  annotations on duplicates. The sitemap and social/schema metadata name the
  primary only. Alias pages remain crawlable where their primary equivalent is
  public. No ranking or Google-selected canonical is guaranteed.
- Keep relative application navigation and storage keys untouched. A learner must
  explicitly export their supported progress from the original address and import
  privately at the desired address. Never silently copy or remove learner data.
- [Cloudflare Pages custom headers](https://developers.cloudflare.com/pages/configuration/headers/)
  allow 100 rules. The artifact retains exact host and top-level allowlists, with
  two single-segment chapter placeholders only. The builder fails if the entire
  packaged chapter inventory differs from the primary sitemap. These namespaces
  are exclusively generated public content. Unknown chapter paths must be 404
  with noindex meta; preview and nonpublic routes retain the default noindex
  header. Do not add a broad wildcard detach, or new private files to these folders.
- Before merge: test preview HTTPS (not a DNS change), exact artifact source commit,
  public sitemap/robots, native route metadata, missing chapter 404/noindex,
  preview noindex and security headers. Confirm the primary and both aliases
  still serve the actual project. After deployment inspect headers and metadata
  on all three actual hostnames, including private route/query and raw-source
  boundary, old and new origin local navigation and unknown route status.
- Existing Search Console HTML proof was issued for the old pages.dev property.
  Keep it for continuity. Verify the new domain or URL-prefix property explicitly
  in the owner's existing Search Console with a genuine proof (do not infer
  verification from the inherited token); submit the primary sitemap only when
  ownership is verified. No AdSense application or ad activation is included.

Rollback: revert the narrowly scoped canonical release and restore its prior
deployment; do not modify DNS, erase the old site, or clear learner storage.

## Planned legacy address retirement: 20 January 2027

The owner-confirmed legacy HTTPS origin `https://sarkaripe.pages.dev` alone receives a prominent red move notice from the Cloudflare finalizer. The destination is the fixed primary homepage `https://www.justmockai.com/`, not an arbitrary or private deep link; the original address also links directly to its existing local study backup page. No query, attempt ID, referrer, browser storage or learner data is sent to the new site. The notice is hidden during active test/practice focus, and modern custom-domain, preview and GitHub Pages views are unchanged. The website remains accessible and no automatic redirect, deletion, DNS change or closure runs on the stated date in this release. A separate owner-confirmed host-only retirement review is required, including preservation of supported export and import.
