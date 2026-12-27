from pathlib import Path
import re
root = Path(__file__).resolve().parents[1]
assert (root / 'CLAUDE.md').read_text().strip() == '@AGENTS.md'
skills = sorted(root.glob('skills/*/SKILL.md'))
assert len(skills) == 3
for f in skills:
    assert f.read_text().startswith('---\nname: ')
count = 0
for f in root.rglob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)', f.read_text()):
        if '://' in target or target.startswith('#'):
            continue
        p = (f.parent / target.split('#')[0]).resolve()
        assert p.is_relative_to(root) and p.exists(), (f, target)
        count += 1
print(f'{len(skills)} skills, {count} local links, cross-tool entry verified')
