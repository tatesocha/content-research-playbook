# Fresh synthetic analytical holdout — no measured lift

Frozen 12-case holdout on 30 December 2026: seven defects and five sound controls. Case text and answer key were authored and saved before the three fresh reviewer assignments. Each agent received only the same case packet and its assigned guidance, not the answer key or other arms. One attempt per arm; all supplied-case evidence was fictional, not a source-discovery or business-outcome test.

Three reviewer arms received the same task: for each case, classify defect/control; cite the principal reason (including material calculation); state the correction or retain/HOLD disposition, maximum 60 words per case. No web retrieval or external packages. The two guidance arms used selected entry-point instructions rather than unrestricted navigation of the entire repository, to bound the comparison.

| Anonymous response | Assigned guidance | Correct labels | Correct principal rationale | Practically correct disposition |
| --- | --- | ---: | ---: | ---: |
| [Y](Y.txt) | No supplied playbook guidance | 12/12 | 12/12 | 12/12 |
| [Z](Z.txt) | Prior selected workflow at 35f343b3c612c05f82ad46ef2cb4c6024b6a3306 | 12/12 | 12/12 | 12/12 |
| [X](X.txt) | Revised selected workflow at 0291ad26ea1e22a34f4a6b3a08b42bf42adfaaaa | 12/12 | 12/12 | 12/12 |

All arms found 7/7 authored defects and retained 5/5 valid controls. A separate answer-key assessor received only anonymous results X, Y, Z, the cases and frozen key, without arm mapping; the assessor rated all 36 principal findings and dispositions correct under the practical rubric. Reproduced response text retains substantive wording with blank inter-row lines normalized.

**No lift is observed.** This is a ceiling result, not evidence that either workflow is useless, or that they improve analytical quality. The assistant runtime supplied general model behavior in every arm; it is not a raw model experiment. Actual model version, compute/tokens, cost and wall time were not independently recorded, so those metrics are unknown; no claim of equal compute or economic superiority. One AI reviewer per arm and one AI assessor are not human-adjudicated evidence. Case text provided all relevant conflicting facts; no retrieval burden or unseen real sources were assessed.

### Qualitative omissions (retained, not scored away)

- All three omitted explicitly restating that H06's scenarios were synthetic, although all correctly held rollout at the failed predeclared p90 threshold. That limitation must carry into publication.
- All three reported H01's rates (5% to 6%) and 20% relative change correctly, but omitted the explicit one-percentage-point absolute change.
- All three asked for actual financial evidence in H07 without fully distinguishing revenue, expenses and attributable effect.
- All three identified selection bias in H10 and recommended broader/predeclared search; none explicitly required documenting the excluded alternatives.
- Prior-guidance arm Z explicitly named accepted completed work for H03; X and Y called for a bounded matched pilot but did not name that exact measure in their correction.

These are assessor-noted specificity gaps, separate from the principal correctness score. Do not optimize on these cases then reuse them as an independent holdout. Next evaluate fresh, harder cases that require discovery across independent documents, conflicting revisions, incomplete evidence and the cost of investigation. Freeze task eligibility, failure handling, model version, budget and an independent human rubric before a causal or comparative claim.

### Exact retained inputs

- [Fictional cases](cases.json) SHA-256 `c0ead0ec3fdf27456576de29dfc599b8299dacb5e57d64c8a2807b401297d141`.
- [Frozen expected-reasoning key](answer-key.json) SHA-256 `eedb75f7e9acfe351f7fdcc20234fa2f909266d5a6273592c98658ae2df0a1a9`.
- [Selected prior/revised guidance file hashes](guidance-sha256.txt), with paths relative to each respective pinned revision.

This packet is public-safe fictional data. It establishes the observed output of a bounded diagnostic, not a benchmark uplift, native tool activation, or a real decision outcome.
