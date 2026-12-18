# Skills

Reusable agent skills for scientifically rigorous, productive bioinformatics work.

## Available skills

| Skill | Purpose |
| --- | --- |
| [bioinformatics-socratic-mentor](skills/bioinformatics-socratic-mentor/SKILL.md) | Delegate computation while keeping the scientific reasoning visible: explanation-first plain-language reporting in every reply, five modes, opt-in assessment, scientific validity safeguards, and optional private learning records. |
| [persistent-analysis](skills/persistent-analysis/SKILL.md) | Reuse loaded R/Seurat and Python interpreters across tasks/conversations through private Slurm queues; supports existing manual sessions and new tmux/screen workers. |
| [storage-reconciliation](skills/workflow/storage-reconciliation/SKILL.md) | Prevent and reconcile storage waste: save gates, sidecar table exports, safe SMB archive verification, manifests, canonical-object audit and `/home` path migration. |
| [seurat-qc-clustering](skills/scRNAseq/seurat-qc-clustering/SKILL.md) | Interactive Seurat QC and clustering: flexible inputs/metadata, dataset-specific QC, capture-aware doublets, diagnostic plots, user-selected sweeps and checkpoint resume in persistent R. |
| [batch-effect-diagnostics](skills/scRNAseq/batch-effect-diagnostics/SKILL.md) | Diagnose sample-associated structure before integration: mixed-cluster pseudobulk, depth-matched cross-sample distances, covariate attribution, ambient limits and reference-label consistency. Includes reusable R functions and a synthetic test. |
| [single-cell-plot-style](skills/scRNAseq/single-cell-plot-style/SKILL.md) | Ethan's default feature/module-map palette, shared feature limits, 0.1 pt points with q99 clipping on MAGIC-imputed expression, and white-to-forest-green expression dotplots on a 0–2.5 colour scale. Includes reusable R plot components. |
| [single-cell-differential-expression](skills/scRNAseq/single-cell-differential-expression/SKILL.md) | Within-state condition contrasts: exploratory Seurat screens, raw-count pseudobulks, sample/design gates and replicated edgeR QL tests. |
| [scrna-integration](skills/scRNAseq/scrna-integration/SKILL.md) | Integration model comparison after diagnostics: paired mixing metrics, displacement versus composition change, detached-island evidence, representation and tuning sweeps, and correction-versus-preservation tables. |
| [scenic-regulon-inference](skills/scRNAseq/scenic-regulon-inference/SKILL.md) | Transcription-factor regulon inference and evaluation: log-normalized loom gates, seeded GRNBoost2, cisTarget pruning, target-set-aware consensus, AUCell and RSS, permuted-expression and shuffled-adjacency controls, and condition limits. |
| [reference-cluster-representation](skills/scRNAseq/reference-cluster-representation/SKILL.md) | Fixed-reference representation in a new dataset, including why a named old cluster is missing or scattered: validated transfer, matched-scope label adequacy, query attrition, composition, marker concordance and query-cluster fate. Separates merged, shifted, altered, depleted, low-confidence and undetected labels; CHOIR, ClustAssess and conformal options; eleven figures and synthetic tests. |
| [multi-reference-cell-annotation](skills/scRNAseq/multi-reference-cell-annotation/SKILL.md) | Multi-reference query annotation: within-label mixing gate, joint versus per-dataset route, each reference's published labels with provenance, per-cluster entropy and region, per-reference calibration on held-out cells, open-set support, marker-panel cross-check and the seven-figure reporting set. |
| [ambient-rna-removal](skills/scRNAseq/ambient-rna-removal/SKILL.md) | Per-capture SoupX and CellBender estimation, visible rho gates, cell-call ownership, and verification that corrected counts reached the accepted object. |
| [spatial-segmentation-cell-matrix](skills/spatial/spatial-segmentation-cell-matrix/SKILL.md) | Spatial transcriptomics segmentation and cell/region × gene matrix generation: platform audit, pixel-scale gate, method triage including segmentation-free, assignment preservation, Xenium Explorer bundle addition without duplication, and capture/boundary/marker-coherence evaluation. |
| [nanoCT-epigenetic-landscape](skills/epigenetics/nanoct-epigenetic-landscape/SKILL.md) | Interactive 3D nanoCT epigenetic landscapes for one region or a CSV: H3K27ac, H3K27me3, EP and optional RNA surfaces on the RNA UMAP, with high H3K27ac red, approved settings and persistent-worker checks. |
| [orthologue-coverage](skills/orthologue-coverage/SKILL.md) | Cross-species signature feasibility: stable-ID resolution, reciprocal score-best versus broader mapping, paralogue ambiguity and assayed/expressed coverage. Includes a metadata-only audit helper. |
| [human-relevancy-evaluation](skills/human-relevancy-evaluation/SKILL.md) | Human relevancy of a non-human disease model: claim ladder, bulk pan-disease resemblance, conserved signature, family and coexpression scoring, disease specificity, SAMap state mapping, annotation transfer, calibration nulls and measurement audits. |
| [scientific-report-writing](skills/scientific-report-writing/SKILL.md) | Paper-style report from existing results: summary, claim-led Results, reproducible Methods and Limitations in `analysis.md`, viewed in VS Code, with technical provenance maintained separately. |
| [bioinformatics-skill-authoring](skills/bioinformatics-skill-authoring/SKILL.md) | Turn a completed analysis into a validated skill: scope and genre, evidence/decision boundary, SKILL.md grammar, synthetic validation, README indexing and installation. Includes a read-only structural checker. |
| [cluster-lineage-tracing](skills/scRNAseq/cluster-lineage-tracing/SKILL.md) | Cluster ancestry: question classification, partition audit, direction-bearing evidence, size-matched flow, six-control falsification and claim-level wording. Includes R audit helpers and synthetic tests. |
| [grill-analysis](skills/workflow/grill-analysis/SKILL.md) | Relentless design interview in numbered rounds: methodological decisions separated from operational ones, facts looked up rather than asked, and each decision appended to `logs/decisions.md` with the alternatives it beat. Owns the project-record layout. |
| [to-analysis-plan](skills/workflow/to-analysis-plan/SKILL.md) | Synthesise a settled design into a frozen `logs/plan.md`; decisions stay in `logs/decisions.md`, where an unresolved method is blocked with options and a recommendation, and each figure names a falsifying outcome. |
| [writing-for-agents](skills/workflow/writing-for-agents/SKILL.md) | Fork of the upstream guide to writing documents agents consume: context pointers, information hierarchy, completion criteria and pruning. |
| [implement-plan](skills/workflow/implement-plan/SKILL.md) | Execute a frozen plan on the persistent worker: plan and object gates, dependency order, checkpoint reuse, validation-first checks, a checkable run record with session and job or an explicit exemption, then the narrative update. |
| [analysis-retro](skills/workflow/analysis-retro/SKILL.md) | Retro on a session: read transcript, run records and Git history, then propose severity-ordered edits, preferring a deterministic check over a prose rule. |
| [wayfinder](skills/workflow/wayfinder/SKILL.md) | Map an effort too large for one session as a shared decision map: destination, frontier, fog of war, out of scope, one ticket per session. |
| [research](skills/workflow/research/SKILL.md) | Delegate one question to a fresh-context agent: primary sources at the installed version, one cited note, linked from the decision it informs. |
| [scientific-debugging](skills/workflow/scientific-debugging/SKILL.md) | Silent numerical defects: a red-capable control or invariant first, minimise, ranked falsifiable hypotheses, one variable at a time, regression check at a real seam. |
| [pilot-probe](skills/workflow/pilot-probe/SKILL.md) | Throwaway probe for one design question: subset run, synthetic fixture or rough plot, kept off the accepted object, decision kept and artefact deleted. |
| [to-questionnaire](skills/workflow/to-questionnaire/SKILL.md) | Missing metadata turned into a questionnaire for the experimentalist or facility, with the data checked first and answer stubs. |
| [migrate-project](skills/workflow/migrate-project/SKILL.md) | Adopt the workflow's records in an existing project: classify it, seed the decision record from contemporaneous sources, and check that Git tracks it. |

The scRNA-seq collection is under `skills/scRNAseq/`. Install the complete
`seurat-qc-clustering` subfolder using the discovery paths below. This skill requires R/Seurat,
Slurm, and the companion persistent-analysis workflow.

The spatial collection is under `skills/spatial/`.

The epigenetics collection is under `skills/epigenetics/`.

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

**2026-12-15 — checkable execution records.** `implement-plan` now bundles a
future-record JSON template, a standard-library checker and fourteen passing
synthetic tests. Slurm-backed object work requires session and job identifiers;
unscheduled execution requires its backend, reason and approval reference; a
file-only stage states its exemption. The tests cover missing fields, controlled
CLI exits and input preservation. This validates parser behaviour only: it does
not prove that recorded runs occurred, and no end-to-end `implement-plan` run was
present in the audited session history. Existing project records are unchanged.

**2026-11-23 — migration and map revision.** `migrate-project` (1,261 words) passes
the structural checker with no warnings, extracted from the three migrations above.
`wayfinder` gained a numbering rule after the TCGA chart: a ticket resolves into
the next `D` entry and the index names it by ticket title, so migrated decisions
and resolved tickets share one scheme. Neither is used end to end yet: no ticket
has been resolved into a `D` entry, and only the live-question branch of the
migration classification has been exercised.

**2026-12-18 — storage-reconciliation and prevention gates.** New
`storage-reconciliation` skill (1,145 words, 11 sections) bundles
`archive_paths.py` and `audit_storage.py`; six archive-helper tests and three
audit-helper tests pass on synthetic fixtures, including protected-path refusal,
tar symlink preservation, failed size verification leaving local files intact and
stale-path/README detection. `AGENTS.md` now points to the skill and moved the
long canonical/archive history to `~/.config/opencode/references/storage_and_canonical.md`.
Existing skills received storage gates: no full object per model/stage/candidate,
no duplicate shared inputs, archive-before-delete, and an opt-in SoupX adjusted
matrix flag; ambient provenance and batch-effect diagnostic tests passed after
the changes. What this does not establish: live SMB upload behavior, independent
agent compliance, or that every existing project README already declares its
canonical object; a project audit is still required before the `/home` move.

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
| A large object, duplicate checkpoint, archive cleanup or `/home` move is needed | `storage-reconciliation` |
| An existing project needs decision and run records | `migrate-project` |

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

Use **migrate-project**. It classifies each project, seeds `logs/decisions.md` from
what the record already proves, and checks that Git actually tracks the result.
Three projects were migrated this way on 2026-11-23; the worked examples and the
two `.gitignore` failures are in the skill.

The rule worth remembering without loading it: migrate forward, not backward.
Finished and dormant analyses are left alone, a reconstructed entry carries its
source and the date it was written, and a missing seed, session or job stays
missing.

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
homology edges without BLAST. The coexpression-conservation module was exercised
on 2026-11-30 with 8,000 held-out human glioma cells; no Neftel program passed the
reciprocal partner-conservation rule, while the Beck cycling comparator passed but
was equally coherent in normal and non-neural contexts. The run, claim check and
figures are recorded in the analysis. The skill is documentation-only and adds no
analysis code. Its structural checker passed, its local links and twelve reference
pointers resolved, activation prompts were recorded, and key quoted numbers were
checked against retained analysis records; the checker does not judge scientific
validity.

`single-cell-plot-style` now bundles seven synthetic R fixture groups
([validation record](skills/scRNAseq/single-cell-plot-style/references/validation.md)),
re-run on 2026-12-15 with R 4.4.2, ggplot2 4.0.2, scales 1.4.0 and colorRamps
2.3.4. They cover shared feature-colour mappings, retained negative scores,
dotplot endpoint saturation, explicit palette overrides, categorical overflow,
cluster order and 300 dpi JPEG export. A mutant that ignored shared limits failed
as required. The original 2026-11-05 report (Slurm job 40501) did not retain its
test file, so the new suite is the reproducible baseline. Separately, Ethan's
visual corrections on a 43,777-cell UMAP reduced point size from 0.5 to 0.3 to
0.1 and recorded `max.cutoff = "q99"` for MAGIC-imputed expression. These tests
validate helper mechanics, not a universal point size, clipping policy or
biological interpretation.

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

**2026-12-04 — SCENIC regulon inference.** `scenic-regulon-inference` (1,266
words, 11 sections) passes the structural checker with one accepted warning (no
licence field). Its synthetic consensus test passes eight assertions covering
signs, duplicate targets, run support and the minimum-target rule. The real run
used the accepted 57,851-cell gal-reference object with five seeds 42–46 (GRN
array `47683`), cisTarget `47688`, consensus `47694` and AUCell `47695` in
persistent session `scentinel-scenic-r` (job `47670`). It gave 60 consensus
regulons and a 32-regulon high-confidence set; the five-run permuted pilot null
was 65 at ≥3/5 and ≥10 targets and 5 at 5/5 and ≥20. A single run was not
specific: the real pilot gave 308 modules versus 370 from permuted expression,
and shuffling TF–target pairs reduced 272 modules to 172. What this does not
establish: the null was estimated on 2,200 cells, not full size; co-expression is
not causal; and the genotype comparison is descriptive and partly confounded
with batch.

**2026-12-07 — Multi-reference cell annotation.** `multi-reference-cell-annotation`
(1,322 words, 12 sections) passes the structural checker with no warnings. Its
synthetic consensus test passes from a clean shell (R 4.4.2, ggplot2; no Slurm,
file-utility exemption). The real run used the accepted 57,851-cell query and four
references (Dillon 98,884, Marques 12,671, Michki 6,092, Nguyen 29,387 usable;
persistent sessions `scentinel-annotation-reference-r` job 47566 and
`scentinel-annotation-nguyen-r` job 50038). Overall iLISI was 1.14–1.44, but the
within-label same-dataset fraction was 0.951 for Harmony and 0.934 for scVI, so the
joint embedding was rejected for per-dataset mapping. The per-dataset calls split
systematically (Dillon/Marques `NB_typeI`, Michki `INP`, Nguyen `GMC`), which the
heatmap and consensus UMAP report. What this does not establish: the synthetic
tests validate helper logic, not biological labels; the consensus is a correlated
vote, and the VNC/optic-lobe references are regional sensitivity, not ground truth.

**2026-12-08 — Multi-reference cell annotation, calibrated.** The skill was revised
around the per-dataset no-consensus route and per-reference calibration (1,600
words, 12 sections, structural checker clean). Both R test files pass from a clean
shell (R 4.4.3; data frames only, file-utility exemption). Held-out accuracy was
0.89–0.96 per reference, but transfer scores below 0.5 corresponded to 42–56%
accuracy (versus 90–97% at or above 0.5), so the fixed 0.5 cutoff was replaced by
an isotonic score-to-accuracy curve; Ethan chose a 0.7 confidence target
(71–80% implied accuracy). On the
57,851-cell query, 1.8% of tumour cells then had no confident reference and 66%
had at least three; the September 2024 object was 0.05% and 78%. The revision
recorded two observed defects: `isoreg` returns fitted values in sorted-score
order while `x` stays in input order, and a marker table bound by position after a
lexicographic cluster sort silently shifted calls. What this does not establish:
calibration measures consistency with each reference's own vocabulary, not
biological truth, and no permuted-label null was run.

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
structural checker on 2026-11-20, and was revised on 2026-11-30 with the Explorer
polygon check. The evaluation helper covered perfect, merged, split and unmatched
assignments, duplicate transcript IDs and a cells table without
`transcript_counts`; the input audit covered a minimal Xenium directory and
missing inputs. The Dec25 Xenium evidence recorded full-resolution tiled Cellpose
at 151,251 cells, 41.3% ROI capture (56.1% of Xenium-assigned transcripts) and
median purity/recall 0.947/0.945. The Explorer deliverable filtered 151,251 mask
labels to 149,184 polygons with assigned transcripts (md5 `67bbb247…`), and the
filtered file is the one used for the import (Slurm job 47537). A 2026-12-01
revision added the shared-bundle consolidation rule after two standalone XR
import copies (27 GB and 25 GB) were merged into the 35 GB benchmark bundle as
method directories plus root pointers and deleted, freeing 52 GB; the pointers'
referenced paths were verified but were not opened in Explorer. The tests
establish metric computation, input handling and polygon packaging, not
biological correctness, marker specificity, or CosMx/MERSCOPE support; BIDCell's
1 mm² pilot completed (5,450 cells) and ComSeg was not viable at this density.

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

`nanoct-epigenetic-landscape` passed the structural checker with zero errors or
warnings and 21 synthetic Python tests on 2026-12-18
(`/usr/bin/python3 tests/test_landscape_3d.py`; Python 3.10.12, NumPy 1.24.2,
SciPy 1.10.1, Plotly 5.13.0, pysam 0.20.0). The tests cover region/CSV parsing,
`chr`-prefix and missing-chromosome fragment checks, zero-coverage intervals,
barcode alignment, EP sign, shrinkage order invariance, kNN transfer, synthetic
surface peak recovery, high-ac-red palettes, colour limits and 3-versus-4-panel
HTML round-trips. The completed 2026-12-17 merged01 run supplied known-answer
evidence against archived `ENH:nvy1` HTML; the new helper is synthetic and loads
no research object. This validates software behaviour, not biological activity or
regulatory causality; activation was checked by manual cold-read prompts recorded
in the skill's [validation record](skills/epigenetics/nanoct-epigenetic-landscape/references/validation.md).

On an HPC, run resource-consuming checks through your scheduler. The skill can also be checked with Codex's official `skill-creator/scripts/quick_validate.py` when available.

See [evaluation results](skills/bioinformatics-socratic-mentor/references/evaluation-results.md) for what was actually tested. The original personal version was behaviorally evaluated with Codex. Claude Code and OpenCode installation paths/format support have been checked against their documentation, but runtime behavior in those agents has not been tested. Long-term learning effectiveness remains unverified.

## License and sources

[MIT](LICENSE). Adapted teaching techniques and third-party notices are documented in [sources.md](skills/bioinformatics-socratic-mentor/references/sources.md). No external reference repository is needed at runtime.
