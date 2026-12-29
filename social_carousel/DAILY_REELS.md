# Daily Reels

| IST | Format | UTC |
| --- | --- | --- |
| 06:00 | Independent 15-second MCQ Reel | 00:30 |
| 08:00 | Five concept teaching cards + promo | 02:30 |
| 13:00 | Image-based MCQ carousel + promotion | 07:30 |
| 18:00 | Independent 15-second MCQ Reel | 12:30 |
| 20:00 | Five concept teaching cards + promo | 14:30 |
| 22:00 | Independent 15-second MCQ Reel | 16:30 |

See PUBLISHER_RULES.md. The 06/18/22 workflow starts only on the approved default branch and current dated slot; never reuses historical test issue #812. Locked issue #820 accepts only owner-created `reel-recover YYYY-MM-DD HH` for 06,18 or22 today only, fresh within 10 minutes, within 45 minutes (06) or 90 minutes (18/22), no reruns. The new plan begins Dec 29 at 18:00 for Reels; the past 06:00 on that date and all prior slots cannot be backfilled. Same ledger and lock as carousels. No automatic retry of reserved/ambiguous/failed slot. Both IG_PUBLISH_ENABLED and IG_REEL_PUBLISH_ENABLED can pause. All three use independently verified fresh Easy questions with 15-second guess, seven-second answer, five-second CTA (27 seconds total), excluding prior questions or existing historical pair reservations. No new paired morning or concept Reel. No live test or backlog. See preview workflow for all three actual MP4 checks.

Every Reel and branded cover uses exact top label `NORCET • Staff Nurse` as generic exam-preparation branding, not verified PYQ provenance. Explanations use short beginner-friendly plain English, explain unavoidable medical jargon, and retain clinical accuracy and source evidence. No Hinglish.

Gemini continues the existing source-bound drafting and independent review; it does not create unsupported clinical facts or bypass source/duplicate checks. Replenish the vetted reviewed Easy fact reserve when `DAILY_REEL_RESERVE_LOW` reports fewer than 30 eligible unused facts (under ten days at three Reels/day). At zero, fail closed with no post, no silent repeat and no unsupported generation. The reviewed finite reserve is not a multiyear uptime guarantee.
