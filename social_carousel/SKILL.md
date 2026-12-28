# SarkariPe Nursing Instagram publishing skill

This is a project-local maintainer guide, not a system-installed ChatGPT skill.
Read the authoritative [PUBLISHER_RULES.md](PUBLISHER_RULES.md) and [README.md](README.md)
before changing any publisher code.

## Permanent content schedule

| Indian Standard Time | Content |
| --- | --- |
| 06:00 | Easy-first NORCET/staff nurse practice MCQs, approximately 2 Easy : 1 Medium. |
| 11:00 | Original image-based nursing questions: reviewed, legible educational diagrams with no answer clue. |
| 14:00 | One clear nursing concept in simple English, five visual teaching cards, no MCQs. |
| 18:00 | Easy-focused nursing MCQs, approximately 2 Easy : 1 Medium. |
| 22:00 | Verified previous-year NORCET/government nursing Easy or Medium practice; official paper and matching final key required. |

Current state: all five modes enabled. The image and past-question reserves are finite and fail closed when insufficient; never substitute generic practice. National BHU Nursing Officer and state Kerala PSC are accurately identified, not NORCET unless verified.

## Artwork and content

- Use the approved blue sky/white/dark-blue SarkariPe Nursing theme, original
  open-book logo, Inter typography, mint answer highlight and social branding.
  Six 1080×1350 JPEG slides; same established design. No publishing time
  on artwork or in public captions.
- MCQ mode: Q1 / answer, Q2 / answer, Q3 easy unanswered challenge, then
  sixth generic promotional card. Explain in learner-friendly English,
  never expose the bonus answer. Ask readers to comment their answer,
  save, share and follow. Concept mode: five sourced teaching cards plus
  the same generic promotion; no invented question or exam label.
- Promotion references actual verified benefits, counts only while fresh,
  site link-in-bio, Instagram handle and Telegram. No copied competitor
  artwork or questions. Independent, source-supported adaptations only.
- Preserve explicit difficulty labels; never invent a previous-year
  source, question number, year, answer or reference. No recalled or
  unofficial item may be presented as a verified PYQ. If evidence is
  missing, leave the year blank and don't assert verified PYQ status.
  Fail closed when content is insufficient.

## Safe publishing

- Only verified official Meta Graph API account @sarkaripe.nursing.
- Preserve existing cron/recovery schedule, verified test gate, pause
  variable, account/quota checks, one shared concurrency group,
  write-ahead reservation and publish intent, exact permalink verification,
  and state branch. Every normal and authorized recovery route shares the
  same dated logical slot. No duplicate live test, extra scheduler,
  credential change, force-push or blind retry after unknown publication.
- Do not repeat reserved/published question IDs or exact/near-duplicate
  stems; retain historical evidence. Concept IDs are separately reserved;
  fewer than 3 unused concepts: notify and author verified new topics.
  No automatic recycling. Monitor IMAGE_RESERVE_LOW and PYQ_RESERVE_LOW when fewer than three eligible posts remain; replenish verified distinct material. Maintain the evidence ledger.
- Keep `[CF-Pages-Skip]` on temporary media/state commits; no carousel
  media in main. Test exact source, full readiness and current-base CI;
  never bypass safety or publish as part of a content-only PR.
