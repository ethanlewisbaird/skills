# Skills

Reusable agent skills for scientifically rigorous, productive bioinformatics work.

## Available skills

| Skill | Purpose |
| --- | --- |
| [bioinformatics-socratic-mentor](skills/bioinformatics-socratic-mentor/SKILL.md) | Delegate computation while developing the scientific reasoning needed to challenge and defend an analysis. Includes five teaching modes, active assessment, scientific validity safeguards, and optional private learning records. |
| [persistent-analysis](skills/persistent-analysis/SKILL.md) | Reuse loaded R/Seurat and Python interpreters across tasks/conversations through private Slurm queues; supports existing manual sessions and new tmux/screen workers. |
| [seurat-qc-clustering](skills/scRNAseq/seurat-qc-clustering/SKILL.md) | Interactive Seurat QC and clustering: flexible inputs/metadata, dataset-specific QC, capture-aware doublets, diagnostic plots, user-selected sweeps and checkpoint resume in persistent R. |
| [batch-effect-diagnostics](skills/scRNAseq/batch-effect-diagnostics/SKILL.md) | Diagnose sample-associated structure before integration: mixed-cluster pseudobulk, depth-matched cross-sample distances, covariate attribution, ambient limits and reference-label consistency. Includes reusable R functions and a synthetic test. |
| [single-cell-plot-style](skills/scRNAseq/single-cell-plot-style/SKILL.md) | Ethan's default feature/module-map palette, shared feature limits, and white-to-forest-green expression dotplots on a 0–2.5 colour scale. Includes reusable R plot components. |
| [single-cell-differential-expression](skills/scRNAseq/single-cell-differential-expression/SKILL.md) | Within-state condition contrasts: exploratory Seurat screens, raw-count pseudobulks, sample/design gates and replicated edgeR QL tests. |
| [scrna-integration](skills/scRNAseq/scrna-integration/SKILL.md) | Integration model comparison after diagnostics: paired mixing metrics, displacement versus composition change, detached-island evidence, representation and tuning sweeps, and correction-versus-preservation tables. |
| [reference-cluster-representation](skills/scRNAseq/reference-cluster-representation/SKILL.md) | Fixed-reference representation in a new dataset, including why a named old cluster is missing or scattered: validated transfer, matched-scope label adequacy, query attrition, composition, marker concordance and query-cluster fate. Separates merged, shifted, altered, depleted, low-confidence and undetected labels; CHOIR, ClustAssess and conformal options; eleven figures and synthetic tests. |
| [ambient-rna-removal](skills/scRNAseq/ambient-rna-removal/SKILL.md) | Per-capture SoupX and CellBender estimation, visible rho gates, cell-call ownership, and verification that corrected counts reached the accepted object. |
| [spatial-segmentation-cell-matrix](skills/spatial/spatial-segmentation-cell-matrix/SKILL.md) | Spatial transcriptomics segmentation and cell/region × gene matrix generation: platform audit, pixel-scale gate, method triage including segmentation-free, assignment preservation, Xenium Explorer bundle addition without duplication, and capture/boundary/marker-coherence evaluation. |
| [orthologue-coverage](skills/orthologue-coverage/SKILL.md) | Cross-species signature feasibility: stable-ID resolution, reciprocal score-best versus broader mapping, paralogue ambiguity and assayed/expressed coverage. Includes a metadata-only audit helper. |
| [human-relevancy-evaluation](skills/human-relevancy-evaluation/SKILL.md) | Human relevancy of a non-human disease model: claim ladder, bulk pan-disease resemblance, conserved signature, family and coexpression scoring, disease specificity, SAMap state mapping, annotation transfer, calibration nulls and measurement audits. |
| [scientific-report-writing](skills/scientific-report-writing/SKILL.md) | Paper-style report from existing results: summary, claim-led Results, reproducible Methods and Limitations in `analysis.md`, viewed in VS Code, with technical provenance maintained separately. |
| [bioinformatics-skill-authoring](skills/bioinformatics-skill-authoring/SKILL.md) | Turn a completed analysis into a validated skill: scope and genre, evidence/decision boundary, SKILL.md grammar, synthetic validation, README indexing and installation. Includes a read-only structural checker. |
| [cluster-lineage-tracing](skills/scRNAseq/cluster-lineage-tracing/SKILL.md) | Cluster ancestry: question classification, partition audit, direction-bearing evidence, size-matched flow, six-control falsification and claim-level wording. Includes R audit helpers and synthetic tests. |
| [grill-analysis](skills/workflow/grill-analysis/SKILL.md) | Relentless design interview in numbered rounds: methodological decisions separated from operational ones, facts looked up rather than asked, and each decision appended to `logs/decisions.md` with the alternatives it beat. Owns the project-record layout. |
| [to-analysis-plan](skills/workflow/to-analysis-plan/SKILL.md) | Synthesise a settled design into a frozen `logs/plan.md`; decisions stay in `logs/decisions.md`, where an unresolved method is blocked with options and a recommendation, and each figure names a falsifying outcome. |
| [writing-for-agents](skills/workflow/writing-for-agents/SKILL.md) | Fork of the upstream guide to writing documents agents consume: context pointers, information hierarchy, completion criteria and pruning. |
| [implement-plan](skills/workflow/implement-plan/SKILL.md) | Execute a frozen plan on the persistent worker: plan and object gates, dependency order, checkpoint reuse, validation-first checks, a run record with session and job, then the narrative update. |
| [analysis-retro](skills/workflow/analysis-retro/SKILL.md) | Retro on a session: read transcript, run records and Git history, then propose severity-ordered edits, preferring a deterministic check over a prose rule. |
| [wayfinder](skills/workflow/wayfinder/SKILL.md) | Map an effort too large for one session as a shared decision map: destination, frontier, fog of war, out of scope, one ticket per session. |
| [research](skills/workflow/research/SKILL.md) | Delegate one question to a fresh-context agent: primary sources at the installed version, one cited note, linked from the decision it informs. |
| [scientific-debugging](skills/workflow/scientific-debugging/SKILL.md) | Silent numerical defects: a red-capable control or invariant first, minimise, ranked falsifiable hypotheses, one variable at a time, regression check at a real seam. |
| [pilot-probe](skills/workflow/pilot-probe/SKILL.md) | Throwaway probe for one design question: subset run, synthetic fixture or rough plot, kept off the accepted object, decision kept and artefact deleted. |
| [to-questionnaire](skills/workflow/to-questionnaire/SKILL.md) | Missing metadata turned into a questionnaire for the experimentalist or facility, with the data checked first and answer stubs. |

The scRNA-seq collection is under `skills/scRNAseq/`. Install the complete
`seurat-qc-clustering` subfolder using the discovery paths below. This skill requires R/Seurat,
Slurm, and the companion persistent-analysis workflow.

The spatial collection is under `skills/spatial/`.

The agent workflow collection is under `skills/workflow/`. The chain is
`grill-analysis` → `to-analysis-plan` → `implement-plan` →
`scientific-report-writing`, with `wayfinder` above it for an effort too large for
one plan. `research`, `pilot-probe` and `to-questionnaire` supply facts or
evidence to an open decision; `scientific-debugging` handles a silent defect;
`analysis-retro` improves the environment afterwards. All are invoked
deliberately and read or write project records only. None loads a research object
except through `implement-plan`, which gates on `persistent-analysis`. Every
stage writes into one project record rather than its own file: the layout and the
decision entry format are in `grill-analysis`.

Port decisions, recorded 2026-11-23: the workflow skills live here under
upstream leading words (`grill`, `wayfinder`, `retro`), each fork keeps upstream
structure and adds a one-line MIT attribution; a plan is written to
`logs/plan.md`, decisions are appended to `logs/decisions.md`, and Methods
summarises them at report time; a cross-question effort will be mapped in a project-root
`wayfinder.md`, with the cross-project map tree under `SCRNAseq/analysis/` when
that skill is built.

**2026-11-23 — workflow set (Tiers 1–2).** Ten workflow skills: nine new or
forked plus the vendored `writing-for-agents`. All pass the structural checker;
`writing-for-agents` carries one accepted warning because upstream states
completion conditions inline rather than labelling them per step. Each skill was
cold-read against three triggering prompts and three near-misses, and audited
read-only against a real project or record: `SCENTINELmay26-reanalysis` for the
plan, run-record and plan-location checks; `2024gal_2026_int` (20 sub-questions)
for the map shape; the project's existing `*_run.json` schema; and the documented
`k`-normalisation defect for the debugging class. The audits changed the
artefacts: two fact-lookup pointers were rewritten for per-question `logs/`, the
plan template moved into `assets/`, the plan moved to `logs/plan.md` because the
report checker requires non-empty Summary, Results, Limitations and Methods, the
run-record table gained `question`, `approval` and `status`, and
`writing-for-agents` was vendored to replace an unmanaged install. A later retro
removed the duplicated record rule: decisions now live only in `logs/decisions.md`,
which `grill-analysis` owns, and `analysis.md` stays a report. What this does
not establish: no grilling round, plan execution, map, probe, questionnaire or
debug loop has been run through the set, so activation remains a cold-read
judgement and the workflow rules are unvalidated in use.

## Using the workflow

The workflow turns a question into a recorded decision, a frozen plan, a run with
provenance, and a report, in that order. Each stage is a skill, and any stage can
be entered on its own without losing what earlier ones recorded. Name a skill in
the request ("use grill-analysis on the May boundary"); the descriptions also
match on task wording, but naming is the reliable route. Where this page and a
skill disagree, the skill is authoritative and this page is the bug.

### Where to start

| Situation | Skill |
| --- | --- |
| A question's design is open, or several choices are entangled | `grill-analysis` |
| The design is settled and needs writing down | `to-analysis-plan` |
| A frozen plan needs running | `implement-plan` |
| Results exist and need a paper-style account | `scientific-report-writing` |
| An effort spans sessions and the next step is unclear | `wayfinder` |
| A count, sign, cluster membership or marker is wrong | `scientific-debugging` |
| A fact is missing and only a collaborator has it | `to-questionnaire` |
| A method's behaviour needs checking against its source | `research` |
| A choice cannot be settled on paper | `pilot-probe` |
| A session cost too much, or an error escaped | `analysis-retro` |

### The chain

```
wayfinder  ──►  effort too large for one session, mapped as decisions
   │
   ▼
grill-analysis ──► to-analysis-plan ──► implement-plan ──► scientific-report-writing
      ▲                   ▲                    │
      └── research, pilot-probe, to-questionnaire ┘

scientific-debugging  on demand, when a result is wrong
analysis-retro        after any stage, changes the environment not the result
```

### One question end to end

| Step | Ask for | What appears | Stop if |
| --- | --- | --- | --- |
| 1 | `grill-analysis` on the question | `logs/decisions.md`, one entry per decision, each with the options it beat | an entry is `blocked` and Ethan has not answered it |
| 2 | `to-analysis-plan` | `logs/plan.md`, frozen at approval and pointing at the decision record | a blocked entry remains, or the object or commit has moved |
| 3 | `implement-plan` | run records in `logs/`, new checkpoints, Methods updated in `analysis.md` | a named check fails, or the plan and the object disagree |
| 4 | `scientific-report-writing` | the `analysis.md` report | a claim has no validation, or an inferential claim has not passed `statistical_reviewer` |

Steps 1 and 2 can collapse into one session, and step 3 can run over several. The
records are the handover, not the conversation: a later session reads `logs/` and
continues without re-deriving the design.

### Who decides what

Methodological choices are Ethan's, every time: normalisation, QC cut-offs,
doublet rate, covariate regression, feature, PC and resolution selection, the
accepted partition, the DE model and comparators, mapping policy, and the design
of any validation supporting a claim. Operational choices are the agent's: file
layout, names, scheduler flags, rendering, record format. The agent states an
operational choice and proceeds; it never presents one as settled policy.

### Two stop signs

1. **A `blocked` entry.** Every stage that entry blocks pauses. Independent work
   continues, labelled provisional.
2. **A value the record does not hold.** It is looked up or asked for. It is never
   inherited as "as before", a package default or an earlier dataset's setting.

## Migrating existing projects

### Migrate forward, not backward

Do not retro-fit records onto a finished analysis, and do not reorganise a project
nobody is working on. Migration applies at the next question boundary. Classify
each project first:

| State | Test | Action |
| --- | --- | --- |
| Live question | analysis or a decision is still in progress | migrate the question (below) |
| Completed and reported | `analysis.md` is written and results are settled | leave it; adopt the workflow at the next question |
| Completed, unreported | results exist, no report | write the report when it matters, then leave it |
| Dormant | no active work | leave it; do not migrate or tidy |

### Inventory the project first, read-only

For each candidate: is it a Git repository, and does one already cover it from a
parent? Is there `README.md`, `analysis.md`, `logs/`, a run record, an accepted
object, a labbook or notebook, and a `.gitignore` that covers objects? Record the
answers; do not change anything yet.

Existing work that does not follow these standards is assumed meaningful, so the
plan for each project is proposed to Ethan before anything moves.

### Minimum viable adoption for a live question

| File | Create it? | Content |
| --- | --- | --- |
| `logs/decisions.md` | yes, seeded | only decisions the existing record proves, each marked `reconstructed` with its source and the reconstruction date |
| `logs/plan.md` | only if the question is not yet run | what remains, with a `blocked` entry for anything unresolved |
| `logs/legacy_runs.md` | yes, once | past runs cited from scripts, headers, labbook dates and sessionInfo, plus what is unrecoverable |
| `wayfinder.md` | only if more than one session of decisions remains | destination and frontier; see `wayfinder` |
| `analysis.md` | no | leave it alone; it is a report and is never converted into a plan |

A reconstructed entry is honest about being late:

```
## D3 — Integration anchors
Date: 2026-11-23
Status: chosen (reconstructed)
Source: analysis.md Methods, "Joint embedding and clustering"; commit e2d6eac
Chosen: RPCA against the two flp samples, dims 1:30, k.anchor=5, seed 1448145
Rejected, and why: not recorded at the time
Blocks: clustering, all downstream contrasts
```

Never invent a seed, session name or Slurm job to fill a gap. `Seed: not
recorded` is the correct value, and it is the reason the next run records it.

### Validate the migration, then commit

- every reconstructed entry names a source that exists;
- no seed, session or job was invented;
- `check_report.py` still passes on any `analysis.md` touched;
- `git status` is clean and objects are ignored, before the first staging;
- `git check-ignore` reports `logs/decisions.md` as trackable, not ignored;
- one commit per project, message `Adopt workflow records for <question>`.

### Hazards

| Hazard | Check |
| --- | --- |
| large objects already tracked | add them to `.gitignore` before staging, and do not rewrite history to remove them without asking |
| several questions in one directory | migrate the question, not the parent directory |
| one accepted object shared by several questions | record it once in the owning question and reference it from the others |
| the only provenance is a notebook | cite the notebook and its date; do not transcribe it as if it were contemporaneous |
| partial decision notes in an old README | move them into `decisions.md` as reconstructed entries, and leave a pointer where they were |
| a project with no Git repository | initialise one at the analysis root with `.gitignore` before staging, as for new work |
| `.gitignore` excludes `logs/` wholesale | the decision record would disappear from Git; ignore `logs/*` and re-include `!logs/*.md`, then confirm with `git check-ignore` |
| a record cites a table or figure that Git excludes | say so in the record and cite the producing commit; the decision stays versioned and the output stays local |

### Start with one question

Pick one live question, migrate it, run one `grill-analysis` round, then check
whether the decision record answers "why did we do this?" without re-deriving it.
Pilots, 2026-11-23: `Dec25_xenium_benchmark/segmentation_evaluation` seeded with
four decisions and a draft plan, and `nanoCT/normalisation_and_inference` with
eight decisions, both while their owning sessions ran. Each produced one of the
two hazards below. Scale after that. If a second project needs the same steps, the migration becomes
a skill of its own rather than a longer README section.


## Install

`scientific-report-writing` produces a paper-style report from existing analyses:
a short summary, claim-led Results, reproducible Methods and explicit Limitations,
maintained as `analysis.md`. It preserves the question, the comparisons and the
uncertainty, keeps commands and run IDs in the technical record, and updates the
maintained generator when one exists. Reports render directly in the VS Code
Markdown preview with relative figures, tables and mathematics.

The bundled standard-library checker verifies one title, the four required sections
and their order, word and display ceilings, sequential figure and table captions,
in-text citations, local image and link targets, unresolved placeholders and
leftover HTML or base64 images. It reports per-section word counts and never
verifies scientific claims or preview layout. See the skill's
[Markdown format guidance](skills/scientific-report-writing/references/markdown_report.md).

Clone this repository to a location you control, then install the **whole skill folder**, including its references and scripts, into your agent's discovery directory. The examples below assume the clone is at `$HOME/skills`; choose a different clone location if that directory already exists.

```bash
git clone https://github.com/ethanlewisbaird/skills.git "$HOME/skills"
```

## Install and keep skills in sync

The repository is the source of truth, and hosts read skills from separate
directories, so an install step is required; linking rather than copying keeps one
copy of every helper, reference and test. `sync_skills.py` links every skill here
into each configured discovery root and reports per-skill state.

```bash
cd "$HOME/skills"
./sync_skills.py check                      # linked / stale-link / copy / absent
./sync_skills.py install                    # create or repoint links
./sync_skills.py install --replace-copies   # also replace real copies with links
```

Roots are listed in the script (`~/.agents/skills`, `~/.config/opencode/skills`).
A real directory is left alone unless `--replace-copies` is given, so an older
copy that holds local edits is not silently overwritten. Directories a root holds
that this repository does not are reported as unmanaged and left alone.

Choose one installation target:

| Agent | Personal discovery directory | Explicit invocation |
| --- | --- | --- |
| Codex | `~/.agents/skills/` | `$bioinformatics-socratic-mentor` |
| Claude Code | `~/.claude/skills/` | `/bioinformatics-socratic-mentor` |
| OpenCode | `~/.config/opencode/skills/` | Ask: “Use the bioinformatics-socratic-mentor skill.” |

Example for Claude Code:

```bash
mkdir -p "$HOME/.claude/skills"
ln -s "$HOME/skills/skills/bioinformatics-socratic-mentor" \
  "$HOME/.claude/skills/bioinformatics-socratic-mentor"
```

For Codex or OpenCode, substitute the target directory from the table. OpenCode also discovers `~/.agents/skills/` and `~/.claude/skills/`, so an existing installation there may suffice. A project-specific installation can instead use `.agents/skills/`, `.claude/skills/`, or `.opencode/skills/` as supported by the host. Refresh/restart the host if a new skill does not appear.

The shared `SKILL.md` format is supported by [Codex](https://learn.chatgpt.com/docs/build-skills), [Claude Code](https://code.claude.com/docs/en/skills), and [OpenCode](https://opencode.ai/docs/skills). `agents/openai.yaml` contains optional Codex UI metadata; the mentoring instructions do not depend on it. Use the host's own input and permission tools. Loading the same instructions does not guarantee identical behavior across agents or models.

## Try it

> Use the bioinformatics-socratic-mentor skill in Balanced mode. Help me evaluate whether this differential-expression design supports the biological conclusion, and handle the routine implementation.

Useful switches: “Teach me more”, “Quiz me”, “I want to write this part”, “Complete autonomy today”, “Review what I've struggled with”, and “Skip this question”. A skipped exercise is not evidence of understanding or misunderstanding.

The distributed mentoring skill follows each user's name preferences and project conventions. It does not require a particular salutation, Slurm installation, report format, or local directory layout. On an HPC, it follows the project's scheduling requirements.

## Optional learning record

Mentoring can run without persistent memory. The helper uses Python 3.8+ and the standard library on Linux; it uses `fcntl` and Linux filesystem flags, so native Windows is unsupported and macOS has not been tested. No dependency installation or cloud service is required.

The compatibility default is `${CODEX_HOME:-$HOME/.codex}/learning/bioinformatics-socratic-mentor/record.json`, even under another agent. This is just local storage; Codex need not be installed. To choose an agent-independent private location, pass `--directory` on **every** helper invocation:

```bash
python "$HOME/skills/skills/bioinformatics-socratic-mentor/scripts/learning_record.py" \
  --directory "$HOME/.local/share/bioinformatics-socratic-mentor" inspect
```

Replace `inspect` with `export`, `validate`, `disable`, `enable`, or `erase` as needed. Inspection of a nonexistent record does not create one. Erasure clears helper-managed evidence and leaves persistence disabled; it cannot erase separate exports or backups. Corrections and evidence updates are described in [learning-memory.md](skills/bioinformatics-socratic-mentor/references/learning-memory.md).

Never store patient/sample identifiers, secrets, confidential data excerpts, or raw learner answers. Store only sanitized conceptual evidence outside repositories. The `--sanitized` flag is the caller's assertion, not a privacy detector. Learning records are not included in this repository.

## Validation and compatibility

`orthologue-coverage` passed skill validation and twelve synthetic Python checks on
2026-11-06. These cover global partner selection, ties, measurement stages,
row-order invariance, alias denominators, inconsistent-input rejection, CLI output,
component chaining, overlap thresholds and assay separation. Its helper reproduced
all 36 original fly glioma coverage rows; the warning extension additionally matched
the existing 20 family and 90 pathway-overlap diagnostics. Warnings flag large
candidate mapping components and shared expressed genes for review without changing
mapping or coverage. This validates the implementation, rather than biological
conservation or a disease classifier.
Run `python skills/orthologue-coverage/scripts/test_audit_coverage.py` for the
portable synthetic checks; the pilot data are not bundled with the skill.

`human-relevancy-evaluation` replaced `samap-alignment` on 2026-11-20. It was
built from the completed fly-versus-human glioma analysis (bulk pan-cancer ranking,
conserved program and family scoring, disease specificity, SAMap state mapping,
calibration and annotation transfer), and the SAMap module retains every observed
gotcha: categorical-obs loss, shared-interpreter name collisions, the pandas 3
positional-index bug, padded-graph versus initial-match metadata, and UMAP
initialisation fallback. The documented graph-reuse path reproduced 338,910 stored
homology edges without BLAST. A coexpression-conservation module was added on
2026-11-23 from a provisional fly-versus-human pilot; its independent human
network and cross-species partner statistic remain decisions. The skill is
documentation-only and adds no analysis code. Its structural checker passed, its
local links and twelve reference pointers resolved, activation prompts were
recorded, and key quoted numbers were checked against retained analysis records;
the checker does not judge scientific validity.

`single-cell-plot-style` passed skill validation and synthetic R checks on
2026-11-05 (Slurm job 40501; R 4.4.2, ggplot2 4.0.2, scales 1.4.0,
colorRamps 2.3.4): shared feature-colour mappings across different panel ranges,
retained negative scores, dotplot endpoint saturation, explicit palette overrides,
and 300 dpi JPEG export. These checks did not load scientific analysis objects.

`single-cell-differential-expression` passed skill validation and 19 synthetic R
checks on 2026-11-06 in Slurm job 40677. Checks cover aggregation/metadata alignment,
replication and confounding gates, paired designs, QL effect direction and BH FDR,
Seurat detection filtering/Bonferroni values and unchanged input objects. See its
[validation record](skills/scRNAseq/single-cell-differential-expression/references/validation.md)
for versions, command, source hashes and task logs. It selects methods from the
experimental design; it does not turn cell partitions into biological replicates.

`scrna-integration` passed syntax and synthetic R checks on 2026-11-17: ARI identity
and symmetry, focal purity and pure-group counts against a deterministic fixture,
distance-summary extraction, marker/top-gap/reference dominance handling, and
neighbour composition of a detached island shared across four samples. The fixture
is synthetic; no fitted model or analysis object was involved.

`reference-cluster-representation` was extended on 2026-11-20 with the
missing-cluster branch: matched-scope label adequacy, query attrition, marker
discordance and the `indistinct_in_scope`, `unresolved_reference_definition` and
`state_altered` verdicts. All three R test files pass, including merged-in-scope,
attrition-enriched and verdict-precedence fixtures. A real-data pilot used the
shared 43,777-cell September reference in persistent session
`scentinel-sep25-mar26-r5` (Slurm job 46520): CHOIR 0.3.0 split 6/8 in sample
2197 and merged it in 2199, while 13/14 split in both; ClustAssess 1.2.0 gave
high seed consistency for 6/8 (0.94-0.96) and 13/14 (0.89-0.95); marginal split
conformal at alpha 0.1 covered 0.879/0.917 with 3.4-3.6-label sets and no empty
sets. `scConform` was unavailable on Bioconductor 3.20, and scCAD was not run.
The pilot establishes feasibility and the sample-dependent 6/8 boundary; it does
not establish absence, novelty or a biological state. Activation was checked
against missing, scattered and split-cluster prompts; integration-model,
ancestry and generic-annotation prompts were rejected as neighbours.

`ambient-rna-removal` passed synthetic R checks on 2026-11-17: provenance matching
under reordered and subset cells/genes, unknown counts reported rather than
attributed, identical candidates reported as indistinguishable, and fractional
counts not silently rounded into a match. Its SoupX driver and CellBender launcher
were syntax-checked only; neither was run on real data by these tests.

`spatial-segmentation-cell-matrix` passed two synthetic helper tests and the
structural checker on 2026-11-20. The evaluation helper covered perfect, merged,
split and unmatched assignments, duplicate transcript IDs and a cells table
without `transcript_counts`; the input audit covered a minimal Xenium directory
and missing inputs. The Dec25 Xenium evidence recorded full-resolution tiled
Cellpose at 151,251 cells, 86.5% capture and median purity/recall 0.947/0.945.
The tests establish metric computation and input handling, not biological
correctness, marker specificity, or CosMx/MERSCOPE support; BIDCell and ComSeg
corrected runs were still pending.

Run the isolated helper tests on Linux:

```bash
python skills/bioinformatics-socratic-mentor/scripts/test_learning_record.py
```

`scientific-report-writing` passed fourteen synthetic checker tests on 2026-11-20,
covering required sections and order, word and display boundaries and overrides,
reference and code exclusions, figure and table captions and numbering, figure and
table citations, citation order, local images and links, anchors, external scope,
HTML and base64 leakage, placeholders and read-only CLI JSON/exit behaviour. Three
converted reports passed at 2,601 words and 8 displays, 2,552 and 4, and 3,874 and 5;
the 27.8 MB base64 HTML was replaced by a 4-figure Markdown report. Details are in
the skill's [validation record](skills/scientific-report-writing/references/validation.md).
Run `python skills/scientific-report-writing/scripts/test_check_report.py` to
repeat the portable tests. The checker neither decodes raster images nor verifies
scientific claims, numerical agreement or preview layout; those remain separate
checks.

`bioinformatics-skill-authoring` passed fourteen synthetic checker tests on
2026-11-19: frontmatter and name/directory rules, description heuristics, dead
bundled pointers and local links, orphan references, placeholders, completion and
validation headings, OpenAI metadata, long bodies, nested discovery, and
read-only CLI status. Self-application reported 1,592 words and zero errors or
warnings; the repository scan covered all thirteen skills with zero errors and 21
advisory warnings, mostly missing license fields and absent `## Validation`
headings in older skills. The checker is structural only and does not judge
scope, scientific quality or activation. Run
`python skills/bioinformatics-skill-authoring/tests/test_check_skill.py` to
repeat the portable tests.

`cluster-lineage-tracing` passed eight synthetic R fixtures on 2026-11-19
(R 4.4.2, Matrix 1.7.2, RANN 2.6.2): separated and overlapping pairs, directed
and reversed chains, a symmetric graph, per-sample sign agreement, bridge doublet
enrichment, shuffled cell order and invalid-input rejection. A real-data audit on
a 57,851-cell object (persistent session `scentinel-lineage-r`, Slurm job 46638)
exercised the partition, composition, resolution and size-matched adjacency steps
and produced the size-bias and not-assessable rules now in the skill. The fixtures
validate software behaviour; neither run establishes a biological lineage.

On an HPC, run resource-consuming checks through your scheduler. The skill can also be checked with Codex's official `skill-creator/scripts/quick_validate.py` when available.

See [evaluation results](skills/bioinformatics-socratic-mentor/references/evaluation-results.md) for what was actually tested. The original personal version was behaviorally evaluated with Codex. Claude Code and OpenCode installation paths/format support have been checked against their documentation, but runtime behavior in those agents has not been tested. Long-term learning effectiveness remains unverified.

## License and sources

[MIT](LICENSE). Adapted teaching techniques and third-party notices are documented in [sources.md](skills/bioinformatics-socratic-mentor/references/sources.md). No external reference repository is needed at runtime.
