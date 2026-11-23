# Development validation

## 2026-11-23

### Provenance

Forked from `mattpocock/skills` at commit `abeeaf9` (MIT, © 2026 Matt Pocock),
skill `skills/productivity/writing-for-agents`. Vendored so `analysis-retro` and
`bioinformatics-skill-authoring` point at one versioned copy instead of an
unmanaged install.

Files copied: `SKILL.md`, `SKILL-MECHANICS.md`. The pre-existing unmanaged
install at `~/.agents/skills/writing-for-agents` was byte-identical to that
commit before this fork.

### Edits from upstream

1. `license: MIT` added to the frontmatter.
2. The description gained an exclusion clause: human-facing prose, analysis
   reports and package documentation are separate.
3. A `## Provenance` section points at this record.

Nothing else was reworded. The upstream second-person voice is retained as part
of keeping the structure and meaning intact; it is a deliberate departure from
this repository's no-second-person rule for new skills.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/writing-for-agents
PASS writing-for-agents: 1796 words, 8 sections, 0 completion criteria, 1 reference pointers, 0 errors, 1 warning
```

Accepted warning: no `Completion:` criteria. Upstream states completion
conditions inline rather than as a labelled line per step; adding the labels
would rewrite the document rather than fork it. 1,796 words also exceeds the
500–1,600 target for a new skill; the length is upstream's and is unchanged.

### Checks run

- `diff` against the upstream copy: only the three edits above.
- Both relative links (`SKILL-MECHANICS.md`, `references/validation.md`)
  resolve within the folder.
- `./sync_skills.py install --replace-copies` repointed both discovery roots;
  `./sync_skills.py check` reports the skill `linked` in `.agents` and
  `opencode`.

### Limits

This is writing guidance, not executable behaviour: the check establishes
structure, provenance and pointer integrity only. It does not establish that the
guidance improves a document, and it does not measure how the skill activates.
Upstream changes are not followed automatically; re-sync deliberately.
