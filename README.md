# Content & research playbook

A model-neutral research and editorial workflow for AI-assisted teams. Trace material claims to primary evidence, challenge the thesis, make comparisons on equal terms, verify analytical visuals, and preserve what the evidence actually supports from investigation through publication. The operating manual and project records are private; the following examples are already public.

## Public work

| Published example | What to look for |
| --- | --- |
| [Operating Desk — The operating value gap](https://operatingdesk.sh/for/private-equity/research/) | An operating question linked to financial evidence. Reported market context, an illustrative model, and unobserved customer outcomes remain distinct. |
| [Portwell — When a green check goes stale](https://portwell.co/when-green-checks-go-stale) | A fictional release review explains why past test evidence may no longer apply. The published brief proposes a technique and identifies its limits; it is not an experiment. |

Both public pages were retrieved on December 30, 2026. Their publication is observable, but this does not establish which playbook version produced them, validate every cited claim or show a subsequent commercial outcome. See the [documented decision example](examples/published-decision.md) for that distinction.

## How work moves across the portfolio

**Research** identifies an opportunity and evidence → **[Design](https://github.com/tatesocha/design-skills)** translates it into original creative direction and product experience → **[Engineering](https://github.com/tatesocha/engineering-playbook)** implements, verifies and releases authorized changes → **Research** measures actual outcomes and revises the thesis. Each handoff carries a decision, evidence, uncertainty and a named next gate; none grants deployment or publication authority.

The [Product Management Playbook](https://github.com/tatesocha/product-management-playbook) owns the decision and its
outcome contract. The shared [evidence-gated learning loop](https://github.com/tatesocha/engineering-playbook/blob/main/skills/evidence-gated-learning/SKILL.md)
turns verified failures or useful patterns into candidate workflow changes, tests them on untouched work and requires
independent promotion. For founder-led content, the [content evidence cycle](skills/content-evidence-cycle/SKILL.md)
connects source evidence to an approved editorial pack, authorized publication, observed analytics and qualified
conversations, and the next hypothesis. Prepared content is not published, and reach is not business impact.

Start with [AGENTS.md](AGENTS.md); Claude loads [CLAUDE.md](CLAUDE.md). Any other tool can read the same files directly.

## Choose an appropriate research tier

Use the [research question, challenge and tier guide](templates/research-thesis.md). Quick internal questions need a short source-backed answer; standard research needs a claim ledger and editorial review; full reports and consequential claims require all applicable existing verification, independent review and release gates. When in doubt, use the higher tier. A tier never waives existing gates.

Use the [analytical quality and outcome receipt](templates/research-quality.md) for claim-level source support, citation correctness/completeness, independent numerical evidence and actual decision outcomes. For a hands-on example of the difference between structural consistency and sound research, run the [analytical challenge benchmark](examples/analytical-benchmark/README.md).

## Start here
- [Research evidence](skills/research-evidence/SKILL.md): original sources, claim ledger, publication-ready visual evidence; [multilingual source and transcript review](skills/research-evidence/references/multilingual-source-review.md) when working across languages.
- [Competitive research](skills/competitive-research/SKILL.md): comparable peer cohorts and product/content opportunity analysis.
- [Content evidence cycle](skills/content-evidence-cycle/SKILL.md): weekly review, original content, revisions and publication proof.
- [Portfolio handoff](portfolio/HANDOFF.md): current canonical work and next gates.
- [References](REFERENCES.md): design and engineering source repositories; use those skills rather than duplicating them.

For marketing-copy or cross-brand sameness audits, use the [marketing distinctiveness inventory](templates/marketing-distinctiveness.md) in the project record; the design repository owns the visual/editorial comparison.

For relevant buyer discovery, positioning or commercial handoff use the same inventory's SPICED extension and its [pinned design companion](skills/content-evidence-cycle/references/dependencies.md). It is private evidence, not a five-part public copy template.

Copy the relevant [source ledger](templates/source-ledger.md), [mandatory long-form exhibit ledger](templates/exhibit-ledger.md), [machine-readable editorial evidence](templates/editorial-evidence.md), [weekly review](templates/weekly-board.md) or [handoff](templates/handoff.md) into the existing project record, not a new queue. Run `python3 scripts/check.py` to check this repository's structure and local links. This is a process check, not certification that a model followed it. For the separate bounded editorial evidence contract, see its exact CLI and frozen fixture tests in the linked template.
