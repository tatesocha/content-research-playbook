# Controlled analytical challenge benchmark

Eighteen intentionally fictional mini-articles, sixteen analytical defects and two sound controls. This is a diagnostic set, not a validated model-quality benchmark, source truth test, random sample, or performance claim. The passages and answer key were frozen before running the structural contrast; a small labeled hand-authored corpus is susceptible to memorization and cannot establish generalization.

1. Give a reviewer only [cases.json](cases.json), without the [answer key](answer-key.json). Freeze reviewer identity/method/version, date, time/cost, whether any answers were previously seen, and the intended scope before assessment. For each case, record its primary material defect (or no material flaw), a reason citing case evidence, what would fix the argument, and whether the recommendation should be held. Use the taxonomy in the answer key after review or supply category names without case mappings. Reviewers can identify additional substantiated issues separately rather than being penalized for sound analysis.
2. Score exact primary finding separately from meaningful rationale and proposed correction. Record true defects found out of sixteen, valid controls retained out of two, false positives, missed defects, and any unassessable case individually. Have an independent assessor judge reasoning and decision implications before interpreting the score; a matching label alone does not prove understanding.
3. Compare the same passages to the existing [bounded editorial validator](../../scripts/check_editorial_evidence.py), which checks declared parity and structure, not source truth or analytical merit. The [test](../../tests/test_analytical_benchmark.py) puts each fictional passage into a structurally valid existing fixture's BODY slot and performs actual CLI checks. An accepted byte record is intentionally not an accepted article. A schema-breaking control proves the structure checker still rejects its intended boundary.
4. For a consequential evaluation, compare unassisted model, original pinned workflow and revised workflow using the same blinded fresh material, equal constraints and independently reviewed answers. Record actual runtime/cost and unknowns; do not claim improvement from fixture labels or self-assessment. Compare workflow versions using fresh blind matched cases before claiming lift; preserve original scores, errors and corrected reasoning. Disclose whether the reviewer was independent, labels known, or a self-review. Do not optimize on this small benchmark and then call it independent proof.

Run from repository root:

```sh
python3 -m unittest discover -s tests -p 'test_analytical_benchmark.py'
```

Expected structural contrast: all eighteen article passages pass the existing structural checker as declared BODY text, including all sixteen analytical defects; the broken structural inventory returns HOLD. These outcomes are verified by the regression test, not an endorsement of the defective articles. No actual reviewer quality, sensitivity, generalization or decision outcome follows automatically. See [review receipt](review-receipt.md) for the bounded local result.

A [fresh, three-arm synthetic holdout](holdout-20261230/README.md) has now been run with 12 additional cases and a separate arm-blind AI assessor. Every arm scored 12/12; no observed lift. Human adjudication, retrieval and actual measurement remain open.
