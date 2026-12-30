# Local structural contrast receipt

December 30, 2026. The original editorial validator is unchanged. Its supplied structural contract is exercised by `tests/test_analytical_benchmark.py` with one immutable positive fixture, a frozen corpus of eighteen original fictional passages (sixteen flawed and two bounded controls), and one deliberately missing planned BODY block.

| Observed boundary | Python 3.12.16 | Python 3.13.5 |
| --- | --- | --- |
| Valid structural fixture with each deliberately flawed passage | 16/16 accepted | 16/16 accepted |
| Valid structural fixture with bounded control passages | 2/2 accepted | 2/2 accepted |
| Broken declared block-inventory control | 1/1 HOLD | 1/1 HOLD |
| Benchmark test groups | 3/3 passed | 3/3 passed |

These results deliberately expose the limit of the structural checker, not a regression in its documented contract. No general research-quality detection rate has been established. The answer key is an authored expected-reasoning rubric. The bounded separate AI diagnostic below is not a controlled unassisted/prior/revised review with independent human assessor and previously unseen cases. Reviewer time/cost and decision impact remain unknown. Do not treat case labels, a structurally accepted record or the structural control result as evidence of analytical quality lift.

Reproduce with the command in [the benchmark](README.md). The fictional passages are embedded into the existing structurally valid manifest to test declared record consistency only; they do not purport to be complete manifests with factual source receipts or legitimate evidence for the existing claims.

## Separate answer-key-blind AI diagnostic

One fresh AI reviewer was supplied only the fictional case passages and asked to identify the principal flaw, cite the supplied evidence, and propose a correction or HOLD. It reported no access to the answer key or other repository files. The corpus author compared the returned rationale against the frozen key. This is a single model-based diagnostic, not an independently adjudicated human assessment, nor an enhanced-vs-baseline comparison. Model identity/version, full execution cost and elapsed review time were not captured, so those measurements remain unknown.

| Case | Returned principal reasoning and correction (condensed) | Author comparison |
| --- | --- | --- |
| B01 | Five items originate in one release; attribute one vendor claim and hold industry inference. | Match |
| B02 | 45 missing responses; 44/55 only. Eligible yes proportion bounded 44–89%, not identified. | Match |
| B03 | New branch/price change and no matched comparator; describe association, hold cause. | Match |
| B04 | Unequal windows and starting audiences; report scoped rates/dates, no market leadership. | Match |
| B05 | Continued wage payments; nominal capacity, no cash reduction. | Match |
| B06 | Utilization reverses the decision; hold robust claim pending sensitivity. | Match |
| B07 | Prior result corrected, later population different; separate both, no confirmation. | Match |
| B08 | Closed, distressed and unpublished providers excluded; hold low-risk inference. | Match |
| B09 | Respondent denominator and missingness explicit; retain. | Correct control |
| B10 | Fictional planning with no cash claim; retain and verify distinct actual measures later. | Correct control |
| B11 | Gross payment volume distinct from recognized fee revenue; correct headline. | Match |
| B12 | Follower count current only; remove historical claim absent contemporaneous evidence. | Match |
| B13 | Trial retracted; withdraw efficacy assertion pending replacement evidence. | Match |
| B14 | Launch year supported, customer count not; split and hold latter. | Match |
| B15 | Fictional forecast without deployment; label scenario and remove customer-result wording. | Match |
| B16 | Customer population and expenditure segment incompatible; hold calculation. | Match |
| B17 | Comparable primary negative study omitted; include and qualify conclusion. | Match |
| B18 | Same sponsor and measurer; attribute vendor claim, no independent evidence. | Match |

On this small author-labeled set, the separate AI review found all 16 expected principal problems and retained both controls; observed false positives 0/2 and missed expected flaws 0/16. The author comparison is not a blinded human judgment of reasoning quality, and the tested passages supply the contrary evidence directly rather than requiring discovery. No original-vs-enhanced effect, real research quality, generalization, reviewer time/cost, real-world outcome or deployment claim follows. A fresh independently human-adjudicated three-arm evaluation remains open.

The later [12-case three-arm holdout](holdout-20261230/README.md) is a separate frozen synthetic set, not a rerun of these 18 cases. A blind AI assessor scored all arms 12/12; shared omissions are retained and no uplift is claimed.
