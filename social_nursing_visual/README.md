# Nursing visual identification pilot — HELD / offline review only

Four newly authored, original NORCET-style visual practice items for Nursing/Staff Nurse education. They are **not previous-year exam questions**, not clinical diagnostic material, and not a live Reel inventory. No live website, social scheduler, state ledger, carrier workflow, model call, secret, or publisher has been modified.

## Review the pilot

Open the self-contained [preview.html](preview.html) locally (download the HTML file itself; it includes the exact original images and question data). It fits a narrow phone viewport, initially hides the answers, and lets a reviewer choose an option and reveal the answer, source-linked English explanation and simple everyday Hindi memory cue. It does not play sound, contact a server, collect data, or publish. Source links can be opened by the reviewer deliberately after answering.

| Pilot | Reviewed answer / learning objective | Difficulty | Authoritative source(s), inspected 1 Jan 2027 (IST) |
| --- | --- | --- | --- |
| 1 | Incentive spirometer | Easy | [Using an incentive spirometer — How to Use an Incentive Spirometer](https://medlineplus.gov/ency/patientinstructions/000451.htm); [How to use your peak flow meter — How to Measure Peak Flow](https://medlineplus.gov/ency/patientinstructions/000043.htm) |
| 2 | Bag-valve-mask resuscitator | Easy | [AccessGUDID — Device Description and manual pulmonary resuscitator definition](https://accessgudid.nlm.nih.gov/devices/07540195000162); [Non-Rebreather Mask — non-rebreathing oxygen face mask definition](https://accessgudid.nlm.nih.gov/devices/00709078004513) |
| 3 | Suturing needle holder | Medium | [Mayo Hegar Needle Holder — reusable suturing needle holder definition](https://accessgudid.nlm.nih.gov/devices/G25004005140); [General-purpose surgical scissors definition](https://accessgudid.nlm.nih.gov/devices/G2021401696150) |
| 4 | QRS complex | Medium | [Clinical Methods — Electrocardiography, definitions of P, QRS, T and PR interval](https://www.ncbi.nlm.nih.gov/books/NBK354/) |

## Visual integrity and rights

All four unlabelled SVGs in `assets/` are original schematic vector artwork authored for this pilot. No protected photo, copied clinical diagram, reproduced manufacturer figure, patient image, ECG data, logos, or third-party illustration assets were used. The full device geometry is illustrative, not an exact commercial model, scale drawing, or instructions for use. The ECG image is a single invented teaching waveform with no voltage/time calibration; it must not be represented as a real tracing or used for diagnosis. The needle holder question targets the **general category** rather than asserting a precise subtype from a stylized drawing.

The primary device registry descriptions and authoritative medical teaching references in `pilot.json` establish the decisive features and exact rationale. The original items have four English options; the correct answer and complete source-backed explanation plus a simple Hindi cue appear only after reveal. Each option order, answer, cue, source locator, art note and exact SVG byte hash are pinned. Changes to any item require a fresh source/visual review.

## Future use (proposal only; not connected here)

- Rotate an original clinically reviewed identification question into an existing Nursing quiz Reel slot when available; do not add a daily post or change historical records.
- Keep the question, image and English A–D choices legible on mobile. The approved stock voice reads the English prompt/options, then gives a 15-second countdown. Reveal the first answer, explain why in simple Hindi with the decisive visual clue, and show no unsafe procedural shortcut.
- If paired as a Q2, leave the answer unrevealed. Do not select a second question whose answer is exposed by Q1's visual cue or explanation. Honor existing uniqueness/used-ID/asset history, account and recovery controls.
- Require independent visual/source review, exact reviewed media candidate, actual narration timing/legibility and preview gates before any future activation. Do not substitute unverified generated clinical imagery, invent diagnostic realism, add copyrighted imagery, or call a paid service. Reserve is deliberately finite; replenish with newly sourced, distinct reviewed items rather than recycle.
- These drafts are separate from public website study files and existing image carousel/publisher banks. The four learning objectives are distinct from the inspected legacy social image inventory (including the existing pulse-oximeter, oxygen-mask component, and surgical-instrument items); no existing questions or assets were removed. Before integration, run full ledger/history/semantic collision checks against all eligible existing pools.

## Offline validation

```bash
python3 social_nursing_visual/validate_pilot.py
python3 -m unittest discover -s social_nursing_visual -p 'test_*.py' -v
```

The five tests check record pin/key/qualifier mutation rejection, unsafe or hidden text in SVG refusal, exact preview binding and actual rasterization of all 800×420 diagrams with Inkscape and Pillow. Visual/source semantic judgment is independently reviewed; fixture tests are not clinical certification. No credentials, provider calls, Instagram/Meta operations, site publishing, or workflow execution are required. The pilot remains explicitly held.
