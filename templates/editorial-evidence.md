# Machine-readable editorial evidence

Use for long-form research and its approved derivatives alongside the [source ledger](source-ledger.md), [exhibit ledger](exhibit-ledger.md) and exact current design skill. This is an editorial consistency contract across portfolio companies, not a new content queue or a release approval.

For full educational guides, reports, papers and substantive articles/decks, also complete the [publication depth review](publication-depth.md). Its additive plan/observation fields share this exact plan pin and existing output digest; use `--publication-depth`. Existing manifests without this scope retain their v1 behavior.

## Prepare and pin

1. Copy the [fictional positive fixture](../tests/fixtures/editorial-evidence-positive.json) as a structural example, not as evidence. Replace **every** fictional source, ID, digest, decision and observation. Keep real project records private in the existing project tracker; don't commit customer data or credentials here.
2. The exact v1 JSON keys are defined in the fixture and [stdlib validator](../scripts/check_editorial_evidence.py). Canonical SHA-256 uses UTF-8 JSON with sorted keys, compact separators, ASCII escaping, no NaN. The plan contains the immutable manuscript revision, date, canonical evidence digest (sources, metrics, claims, figures, glossary), canonical output ID, expected output IDs and exact claim/figure/block inventories and CTA/locale per output. FULL outputs must have identical claim/figure inventories to the canonical output; EXCERPT outputs may include subsets but never claims or figures absent from it. Have an independent reviewer pin the exact plan digest before exporting; never derive the expected digest from the completed receipt or shrink the planned denominator. Revisions require a new plan and review.
3. Record declared observed values from the actual candidate, not a copied plan; use the existing [engineering verification receipt](https://github.com/tatesocha/engineering-playbook/blob/f36677e6cae21ef226f49c5b1621392436834ce5/templates/verification-receipt.json), [CI parity practice](https://github.com/tatesocha/engineering-playbook/blob/f36677e6cae21ef226f49c5b1621392436834ce5/practices/ci-parity.md) and independently pinned runtime/negative-control evidence to verify execution and exact artifact bytes. This manifest does not replace the engineering receipt, authenticate declared evidence or authorize deployment.

## Typed facts

- Stable uppercase IDs for sources, metrics, claims, figures, outputs and editorial blocks. A source records its canonical public HTTPS URL or DOI URL, exact locator (page/table/section), source revision and SHA-256 of the retained input snapshot, published/access dates. The checker validates format and references; it never fetches a URL, checks source truth/rights, or verifies the digest against remote bytes. Record query-dependent provenance in the locator without secrets; fragment locators belong there. CTA fragments, when approved, are preserved verbatim.
- Each metric has a canonical label/definition, evidence category, decimal-string value, unit/currency, population, period, aggregation, exclusions, uncertainty, input digest, source IDs and sample coverage (eligible = observed + missing; or all null and a reason). Units are a bounded v1 vocabulary: count, ratio, percent, percentage_point, currency, currency_per_unit, minute, second. Currency codes are uppercase three-letter strings; reviewers still check valid ISO code and meaning. Distinguish numeric zero with evidence from unknown (null, explicit reason, no input digest or calculation). Missing counts remain missing, not zero.
- Derivations: direct source value (no operands); ratio or cost/unit (numerator / positive denominator with declared operand units); percentage (matching units, subset / whole × 100); percentage points (difference of two percentages, not relative growth); FX (original currency amount × positive target/original rate, original and target currencies, rate source/date). Use exact decimal strings, half-even rounding with explicit decimal places. The validator replays only these formulas; other calculations must be described and independently verified, then recorded as direct derived values with exact input snapshot and methodology review. A declared source is not validation that its data agrees with the metric.
- Claims carry an evidence class and adjacent qualification, referenced metric/source IDs, any contradictory source IDs and a resolution or unresolved state. A corrected claim has a new ID, immutable predecessor ID and correction reason. Cyclic/forked replacements fail; only outputs citing superseded claims or affected figures are held, while unrelated derivatives can retain review. Reapprove changed claims/sources and their affected artifact revisions separately; do not erase the old source record.
- Figure numbers and canonical evidence labels, source asset hash and rights ID remain linked to claim IDs. The output records the derivative hash instead of pretending cropped, reformatted or localized assets are byte-identical. Review against the [exhibit ledger](exhibit-ledger.md) and design skill for truthful visual encoding.

## Output parity and observed proof

Plan one explicit canonical FULL output (article, PDF or deck), then the corresponding PDF/article and each deck/social derivative when in scope. A standalone PDF or deck does not require an invented article or social post. Localized FULL outputs preserve claim/figure inventories; approved EXCERPT outputs are subsets. Each output binds revision, as-of date, locale, exact CTA, artifact hash, planned claim/figure/block IDs, actual rendered claim text plus canonical evidence category/qualification/source references, metric labels/decimal values/units/currency, original FX currency/date, figure labels/numbers/rights/source and derivative digest. Localized rendered labels may differ from canonical labels; the reviewer checks meaning, locale number/currency/date formatting and the actual text.

A planned PASS must include the complete declared semantic inventory:

| Output | Required recorded checks |
|---|---|
| Article | Headings, tables, chart textual/data equivalent, reading order, link targets, locale layout and narrow viewport; indexing separately observed or UNKNOWN. |
| PDF | Headings, tables, chart textual/data equivalent, reading order, link targets, tags and locale layout. |
| Deck | Headings, tables, chart textual/data equivalent, reading order, link targets, locale layout and actual slide-render proof. |
| Channel | Chart/text equivalent, reading order, link targets and locale layout. |

For each check record PASS with exact evidence digest, or HOLD/UNKNOWN with reason. Tables and chart equivalent may be NA only if inapplicable with reason; chart equivalent cannot be NA for any planned figures. A required unavailable render or missing accessibility observation remains HOLD. Indexing UNKNOWN is not a publication failure by itself; actual Search Console observation is separate and requires authorization, never infer it from metadata, sitemap or canonical tag. Locale layout review checks actual headings, whitespace, number and date formats, right-to-left flow, expanding translations, table columns and mobile clipping at intended sizes. A footer should stay concise; position necessary caveats alongside the claim, not hidden or deleted to pass a length budget.

The original bounded prose checks flag heading initial lowercase/all-uppercase (whitelisted acronyms), exact forbidden glossary tokens, within-output duplicate captions, and over-budget footer character counts. No automatic rewriting, semantic quality scoring, title-case grammar checker or cross-language inference. The configured footer budget is a review cue, not a reason to drop substantive information. Every waiver needs a recorded editorial reason. Repeated captions across different derivatives are not collisions. The declared block inventory must match the independently planned block IDs.

## Run

Fixture (only synthetic evidence; output digests are placeholders):

```sh
python3 scripts/check_editorial_evidence.py tests/fixtures/editorial-evidence-positive.json --expected-plan-sha256 fabd0b3cb8ef2d9e260bdce68aff26efba09d3f02d6ff8092a1d93850c43999d
python3 -m unittest discover -s tests -p 'test_editorial_evidence.py'
python3 scripts/check.py
```

Exit 0 = STRUCTURE_CONSISTENT, not proof that an artifact was rendered, has accurate sources, satisfies accessibility or is indexed. Exit 2 = HOLD. The script inspects explicit records, never screens, PDFs, DOMs or network services; it does not authenticate reviewers or artifact digests. Retain actual rendered proof and independent checks in the engineering receipt and existing Linear/Notion record, plus portable Markdown checkpoint.

## Primary reading pointers

- [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/) for typed fields and missing values; [W3C PROV-O](https://www.w3.org/TR/prov-o/) for traceable entities and derivations; [Crossref Crossmark](https://www.crossref.org/crossmark/) for the importance of visible correction histories.
- [W3C WAI complex images](https://www.w3.org/WAI/tutorials/images/complex/) for meaningful textual/data equivalents. [Unicode CLDR numbers](https://unicode.org/reports/tr35/tr35-numbers.html) for locale behavior; manual rendered locale review remains necessary.
- [Vale documentation](https://docs.vale.sh/) for the distinction between style checks and language correctness; [Google canonicalization guidance](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls) for canonical hints, not indexing proof.

These are references, not dependencies or permission to install, copy assets or connect providers.
