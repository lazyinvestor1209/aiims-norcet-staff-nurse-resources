# Future advertising release gate

JustMockAI has no advertising integration enabled in this candidate. Do not
render empty ad placeholders, imitation ads, fake download buttons or ads
until actual publisher approval and an approved release are in place.

Before enabling any ad code:
- Verify the actual publisher identity and approved domain. Do not invent ads.txt
  or a publisher ID.
- Update privacy disclosures and choices to reflect the actual provider and
  configuration. Implement required consent controls, including a Google-certified
  CMP where applicable, before any advertising requests.
- Only use a separately labeled Advertisement region on substantive public
  educational pages. Never insert ads in the active mock simulator, question
  options, timer, navigation, answer review, personal progress, backup, error or
  legal pages.
- Reserve the responsive maximum creative height and width before requesting ads;
  do not add a new above-the-fold block after content is painted. Unfilled units
  must not cause late shifts. Confirm the actual provider supports the chosen sizes.
- Prohibit overlays, deceptive CTA styling and placements adjacent to interactive
  test or download buttons. Check accidental-click risk at 360, 390 and desktop.
- Run the mobile layout and simulated-network lab checks before and after enabling
  real ads. Record actual CLS/LCP and console errors; validate field CWV separately.
  CSS reservation alone cannot establish passing CWV.
- Require a fresh independent policy audit and explicit owner authorization before
  switching the integration on. This document does not activate or submit ads.

Official references:
https://support.google.com/adsense/answer/2660562
https://support.google.com/adsense/answer/13554116
https://support.google.com/adsense/answer/7299563

## Site verification and review handoff

- The real publisher ID is pending. Do not publish a placeholder ads.txt or an unverified account tag. Copy the exact ownership verification method and publisher entry from the owner's AdSense Sites screen for justmockai.com.
- If using ads.txt, publish the verified publisher entry at the domain root, confirm both the apex and canonical www host serve plain text, and keep it out of the educational sitemap. A noindex header for the text file is not a prohibition on crawling.
- Verification is separate from ad serving. Keep advertising requests disabled until the owner completes the approved review and required consent settings. Audit live canonical pages with genuine browser visits, not synthetic ad traffic.
- Keep My Progress, metrics, saved and resume directly available to students, and preserve browser-local data and their noindex policy.
