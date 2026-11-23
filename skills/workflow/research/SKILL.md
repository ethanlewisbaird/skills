---
name: research
description: Delegate an investigation to a fresh-context background agent that reads primary sources and writes one cited Markdown note. For this work the primary sources are the package source at its installed version, the method paper and the official documentation, not a blog post, a tutorial or model recall. Use when a method's behaviour, a parameter's meaning, a version's change or a field's convention must be checked before a decision; running the analysis, choosing the method and writing the report are separate workflows.
license: MIT
---

# Research a question

A decision waits on a fact that is not in this project. This skill sends one
fresh-context agent to find it in the sources that own it, and leaves a cited note
the decision can point at. It does not decide anything, and it does not accept a
secondary account of a primary source.

## Delegate it

Start a background agent with a fresh context window and a single question, so
the main work continues while it reads. Give it the question, the project's
environment and version, and where to write the note. Sending two questions to
one agent returns a note that answers neither well.

Completion: the question and the target path are both stated in the delegation.

## What counts as primary

| Rank | Source | Example |
| --- | --- | --- |
| 1 | the source at the installed version | the function body in the installed package, the pinned commit |
| 2 | the method paper or the software's own documentation | the vignette for that version, the paper's methods |
| 3 | the maintainer's changelog or issue thread | the release note that changed the default |
| 4 | a tutorial or blog post | acceptable only to locate a primary source |

Follow every claim to the source that owns it. "The documentation says" is only
acceptable when the documentation is where the behaviour is defined. For a
numerical default, read the code that sets it, not the prose around it.

A claim the sources disagree on is recorded as a disagreement, with both
citations, not resolved by preference.

Completion: every claim in the note carries a source and a version.

## Write one note

Write to `logs/research_<slug>.md` in the question directory, or to the project's
`refs/` when the finding serves more than one question. Report the path. One note
per question, never a combined file.

The note holds:

- the question, in one line;
- the answer, in a few lines;
- each claim with its source, version and link or commit;
- the date the source was checked;
- what was searched and found nothing;
- what the note does not establish.

Completion: the note exists at the reported path and every claim is cited.

## Link it from the decision

A research note that nothing points at will be lost. Link it from the decision
entry it informed in `logs/decisions.md`, or the effort's decisions file when the
work is mapped. The link is the reason the note exists.

Completion: the decision entry carries the note's path.

## Hand over

A fact that settles a choice goes to **grill-analysis** for the decision, or to
**to-analysis-plan** when the plan is already open. A note that contradicts a
recorded decision returns the decision to Ethan; it does not quietly revise it.

Completion: the next skill is named.

## What this skill does not do

It does not choose a method, run code to test a claim, or write the report. It does
not treat an unsourced answer as a finding. Development checks are in
[the validation record](references/validation.md).
