# SSC authoring source and compatibility build

The reviewed authoring records live under content/ssc. The source index lists each question bank in historical global catalog order and each complete mock manifest in display order. Bank files contain original records, not new question IDs or rewritten options. Keep each bank at or below 50 questions and 256 KiB. On a reviewed release, add only new banks and their SHA-256 digest and count to the source index, extend chapter/topic metadata when needed, and update expected counts. Mock sections use the official subject ID as the filename and are owned exclusively by their manifest. Never edit old questions or change fixed mock order without an explicit versioning/review plan.

From repository root run:
- node deployment/ssc/build-catalog.cjs
- node deployment/ssc/build-catalog.test.cjs
- node website/ssc-catalog.test.cjs

The first command reconstructs website/ssc-catalog.json, a generated compatibility asset ignored by Git. Both public deployment paths call the generator before packaging. Local static previews must generate the file first. The migration preserves the established public URL, schema, UI and local-storage identities. The authoring source and generator stay outside website/ and are not public website assets. The generated compatibility file has the exact pre-migration 340-question SHA-256 befb8ac8dc595b4915957a236fa57ac0d7536f7183680d46f3bc3aa2f4c0d5ad; future appended reviewed records will change the full export digest, while existing record and manifest invariants continue to be enforced.
