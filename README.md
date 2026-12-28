# Content & research playbook

A private, model-neutral operating manual for portfolio research and editorial work. Start with [AGENTS.md](AGENTS.md); Claude loads [CLAUDE.md](CLAUDE.md). Any other tool can read the same files directly.

## Start here
- [Research evidence](skills/research-evidence/SKILL.md): original sources, claim ledger, publication-ready visual evidence.
- [Competitive research](skills/competitive-research/SKILL.md): comparable peer cohorts and product/content opportunity analysis.
- [Content evidence cycle](skills/content-evidence-cycle/SKILL.md): weekly review, original content, revisions and publication proof.
- [Portfolio handoff](portfolio/HANDOFF.md): current canonical work and next gates.
- [References](REFERENCES.md): design and engineering source repositories; use those skills rather than duplicating them.

For marketing-copy or cross-brand sameness audits, use the [marketing distinctiveness inventory](templates/marketing-distinctiveness.md) in the project record; the design repository owns the visual/editorial comparison.

For relevant buyer discovery, positioning or commercial handoff use the same inventory's SPICED extension and its [pinned design companion](skills/content-evidence-cycle/references/dependencies.md). It is private evidence, not a five-part public copy template.

Copy the relevant [source ledger](templates/source-ledger.md), [mandatory long-form exhibit ledger](templates/exhibit-ledger.md), [machine-readable editorial evidence](templates/editorial-evidence.md), [weekly review](templates/weekly-board.md) or [handoff](templates/handoff.md) into the existing project record, not a new queue. Run `python3 scripts/check.py` to check this repository's structure and local links. This is a process check, not certification that a model followed it. For the separate bounded editorial evidence contract, see its exact CLI and frozen fixture tests in the linked template.
