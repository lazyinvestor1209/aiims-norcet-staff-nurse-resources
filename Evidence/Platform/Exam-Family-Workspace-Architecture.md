# Exam-family workspace architecture

The current Nursing workspace remains the authoritative implementation for NORCET and staff-nurse content. Its source paths, parser identities, saved exam versions, scoring engine, theme preferences, URLs and all `nursing-*` learner records are unchanged.

## Routing and identity

- Stable family IDs are defined in `website/exam-registry.js`: `nursing`, `ssc`, and the global filter `all`. An explicit selector choice uses its own `sarkaripe-exam-v1` preference. No existing storage key is renamed or copied.
- A new bare-root visit goes to the shared exam home. A previously selected family is restored. Legacy chapter, mock, progress, metrics, saved, resume and hash links still resolve to Nursing unless a non-content page explicitly requests another family. A legacy resource or mock URL cannot display Nursing data as SSC or silently change the saved selection.
- Shared navigation exposes Home, My Progress, Metrics, Saved and Resume. The family-specific shell exposes Library and Mock series as well. Existing Nursing anchors and full mock entry points are retained.
- Shared counts come from the actual published Nursing `study-metrics.json` unique parser-key count and master catalog; unavailable inventory is not replaced with zero. Shared Nursing completion uses the same existing completion functions and stored keys, read-only. Saved/recent rows retain source links and family labels. The shared shell never loads the Nursing inventory when SSC is selected.

## Adding a family

Add its stable ID, label, adapter and namespace to the registry. The generic shell is data-driven and uses the same current CSS tokens, components and selected theme. Non-Nursing families use a versioned manifest adapter; a null manifest explicitly means no approved content (as with SSC today). The version 1 inventory contract is `{schema:1,exam:"<family-id>",questionCount:<validated count>,chapters:[{id,title,description}],mocks:[{id,title,description}]}`. IDs must remain stable. Content must be reviewed and built from the new family's own data; the adapter rejects another family's catalog. No unreviewed SSC bank is imported by this change.

When the first actual non-Nursing question bank is approved, extend the **shared** manifest adapter with reviewed resource routes and the common quiz/player adapter (not a second family-specific UI). The adapter must resolve exam-owned paths and use `sarkaripe-exam:<family-id>:`-prefixed keys for attempts, history, bookmarks, completion and timing. Historical Nursing data retains its existing keys forever. Family-specific paper timing, marking, exam types and question-bank metadata belong in the manifest/adapter, not hard-coded presentation forks. Do not enable a new question or test route without that complete scoped engine integration and regression checks. There is deliberately no scoring route for SSC yet.

## Regression boundaries

Existing Nursing browser checks still run with an explicit Nursing selection; the new fresh-origin route checks exercise initial All exams, truthful counts, SSC isolation, legacy route ownership, linked Nursing progress, and both mobile and desktop. The published checks enter Nursing explicitly for their existing Nursing assertions. No existing content, automation, theme token, score, history entry or release count is changed.
