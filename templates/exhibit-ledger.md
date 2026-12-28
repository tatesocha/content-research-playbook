# Long-form exhibit ledger and release gate

Use with the [research evidence skill](../skills/research-evidence/SKILL.md), [source ledger](source-ledger.md), and pinned [information-design skill](https://github.com/tatesocha/design-skills/tree/39160cfcf61e8754de34aaa1bc9eaa6fc4bc1a22/skills/design/information-design). The latter owns visual-family selection, design standards and detailed QA. This template owns editorial evidence and release disposition across all portfolio companies. Use it inside the existing project record; do not make a new review queue.

## Artifact identity

Project / audience / intended decision / as-of date:
Canonical manuscript revision and asset digest:
Output targets (PDF, HTML desktop/mobile, presentation, excerpts as applicable):
Pinned design-skill revision / source ledger ID:
Author / independent reviewer:
Planned figure IDs / omitted figures with rationale:

## Exhibit record (repeat for every figure, table, map or explanatory diagram)

- Exhibit ID, section and exact artifact revision:
- Claim ID(s) and source ledger ID(s), original URL/page/section, publication/access dates:
- Reader question and useful answer (comparison, trend, distribution, ranking, flow, association, hierarchy, mechanism, spatial, exact lookup, etc.):
- Evidence status: OBSERVED / REPORTED / INFERRED / FORECAST / SYNTHETIC / CONCEPTUAL / UNKNOWN. Separate statuses within a mixed exhibit; no invented observations.
- Metric semantics (required for quantitative exhibits): precise definition, numerator, denominator, cohort/population, time window, units, currency/conversion date/source if relevant, aggregation, exclusions, missing/unknown handling, uncertainty, sample size and model/estimation assumptions. Mark non-applicable fields with a reason; unknown required evidence remains UNKNOWN, not zero.
- Source values or reproducible calculation / transformation; scope, compatible units and denominator check; exact chart values reconciled to prose and source ledger:
- Chosen figure family and rationale; alternative family rejected and why. For conceptual diagrams: entity, relationship/edge meaning, direction, state or scope semantics and unproven dependencies; no visual encoding of unmeasured magnitude or implied causal effect.
- Encodings (axes, scale/baseline, label hierarchy, time order, legend, color/shape/pattern, non-color cue, annotations); design note or table/diagram where exact lookup or mechanism is clearer:
- Caption and nearby limitations; alternative text or equivalent accessible data/table/text; mark decorative imagery as such; source/rights record:
- Final asset path/digest, exact output locations (page/section/slide/frame), target render proof references:
- Semantic / accessibility / visual / rights / independent review statuses with specific failure/unknown and correction:
- Disposition: PASS / HOLD / OMIT_WITH_RATIONALE. Retain excluded and failed entries in the ledger.

Use the [machine-readable editorial evidence](editorial-evidence.md) for stable claim/source/metric IDs and article/PDF/channel parity. This ledger remains the reader-facing visual-design review, not a replacement for arithmetic replay or a rendered evidence receipt.

## Whole-artifact gate

1. Planned exhibit IDs match actual exhibits in the exact exported artifact; no missing, duplicate or newly unsupported visuals. Every chart value, denominator, unit and caveat agrees with the source and adjacent prose. Unmeasured relationships are qualitative; no misleading plotted scale, causal edge or false quantitative impression.
2. Compare adjacent spreads/pages and the complete artifact: consistent brand typography, useful scale, whitespace and legibility; visual diversity follows differences in reader questions, not gratuitous novelty. Avoid repetitive dashboard-card diagrams or decorative charts when a table, hierarchy, timeline, branching path, precise text or plot answers more directly. Review source annotations in context.
3. Inspect every intended final render: each PDF page at actual reading size and full spread; web at relevant desktop/mobile sizes and zoom; slides or social frames at their target sizes. Verify labels, clipping, overlaps, alignment, asset crops, print/background contrast, mobile overflow, legible captions, source links, reading order, keyboard navigation where interactive, alt text or equivalent accessible data and non-color distinctions. Check actual artifact/renderer/viewport and record what was not run.
4. Reconcile exact final artifact, ledger, rights, source references and reviewer. Missing required evidence, failed accessibility or legibility, stale approval, unsupported claims or unverified intended render remain HOLD; fix relevant exhibits and re-render related pages/derivatives. Optional unrun boundaries are documented separately. An independent reviewer checks the exact candidate; approval is revision-bound and not permission to publish.
5. Record proof in the current Linear/Notion record and portable Markdown handoff. Separate local/export verification from actual hosted/mobile-device/live-publication proof. No public post, provider run, integration or deployment is authorized by this document.

| Output target | Artifact digest / exact revision | Renderer/version and dimensions | Planned vs actual pages/exhibits | Semantic/visual/accessibility result | Independent reviewer and evidence | Status |
|---|---|---|---|---|---|---|
| | | | | | | UNKNOWN |

## Fictional examples (not portfolio performance)

- Comparison: cost per accepted asset in two cohorts of 12 accepted assets. State included/excluded expense, USD/date/window and formula; use same denominator; horizontal bars with zero baseline when comparing magnitude. Reconcile labels to source values.
- Mechanism: draft → two alternative branches → one independently reviewed branch. Draw only recorded edges; label the other branch unreviewed. No imaginary conversion percentages or quantitative funnel widths.
- Trend with incomplete observations: a line chart may leave gaps for missed periods; never interpolate unless explicitly labeled and justified. Source values, missing periods and units remain visible.

Primary reading pointers (consult; do not vendor-copy, install packages or assume provider parity): [FT Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary) for the reader question and visual family; [OpenAI data-analysis guidance](https://help.openai.com/en/articles/9213685-extracting-insights-with-chatgpt-data-analysis) for checking underlying data and chart options; [Anthropic harness design](https://www.anthropic.com/research/harness-design-long-running-apps) for independent evaluation and durable artifact handoffs. Canonical implementation is the pinned design skill, not a provider-specific workflow.
