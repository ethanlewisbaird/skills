---
name: human-relevancy-evaluation
license: MIT
description: Evaluate whether a non-human disease model is relevant to a human disease across bulk, single-cell and annotation evidence. Compare global profiles, conserved signatures and gene families, test disease specificity against other human conditions, map cell states with SAMap, transfer disease annotations and calibrate the result. Use when asking whether a model resembles, models or is relevant to a human disease, or when designing or extending a human-relevancy claim. Orthologue coverage alone is `orthologue-coverage`; within-human integration and differential expression are separate workflows.
---

# Human relevancy evaluation

Human relevancy is a set of claims, not one score. Each method answers a different question and licenses different wording; a negative result in one claim does not erase another. This skill selects the method, fixes the design before results and keeps the evidence inside the claim. Ethan chooses the claim, mapping policy, comparators, scoring unit, specificity panel and null definitions; the skill owns the path and records.

## State the claim

Choose one row before choosing a method. The row fixes what the result can be read as and what it cannot.

| Claim | Method | Licensed evidence | Not licensed |
| --- | --- | --- | --- |
| Measurable | `orthologue-coverage` | coverage and feasibility | conservation of function |
| Relative resemblance | [bulk rank similarity](references/methods/bulk-rank-similarity.md) | ordering under a fixed, unselected metric | diagnosis, lineage or mechanism |
| Conserved measurement | [program scoring](references/methods/conserved-program-scoring.md) | the signature retains human variation when projected | the model has the disease |
| Disease specificity | [disease specificity](references/methods/disease-specificity.md) | human disease association relative to other diseases | model or normal-tissue specificity |
| Family correspondence | [family abundance and coexpression](references/methods/family-abundance-and-coexpression.md) | family-level pattern | gene-level functional equivalence |
| Coexpression conservation | [coexpression conservation](references/methods/coexpression-conservation.md) | module co-variation in independent contexts | disease-specific activation or functional equivalence |
| State correspondence | [single-cell state mapping](references/methods/single-cell-state-mapping.md) | state-level transcriptional correspondence | lineage or malignant-program conservation |
| Annotation overlap | [annotation transfer](references/methods/annotation-transfer.md) | over-representation against a conserved background | tumour-versus-normal effect or independent validation |
| Functional counterpart | independent functional evidence | candidate functional correspondence | anything from expression alone |

A project usually needs several rows. Report each verdict separately; never collapse them into one relevance score. Write the claim with its comparison set, unit, aggregation and method before results.

Completion: a written claim sentence, its table row, and the boundary the result must not cross.

## Audit inputs and mapping

Run or reuse **orthologue-coverage** before any cross-species score. Pin the annotation release, mapping dictionary and identifier namespace; retain unresolved, ambiguous and noncoding features as coverage limits. State the mapping policy and coverage gate before scoring; a numeric support cutoff is not a confidence rank.

Freeze the human side before looking at model agreement: sources, donors, disease states, normal comparators and role budgets. Give each project, donor or role its intended weight and keep primary tissue separate from cultured material. Do not choose references, paralogues or panels because they improve the model's match.

Record quantification provenance: native counts, rounded TPM or unknown. Keep count and length-adjusted views when library chemistry is unresolved. Never impute an unassayed member as zero or pair model samples with human patients. Use the [measurement audits](references/methods/measurement-audits.md) when library chemistry, signature provenance or a gene-gap diagnostic bounds the score.

Completion: a gene audit, a frozen reference manifest, count provenance for each matrix, and a statement of sample independence.

## Pre-specify the design

Write one config before inspecting outcomes. It names the seed, fixed feature background, scoring unit, mapping policy, comparator set, panel size, sensitivity panel and every inclusion rule. Save it with the run.

Choose the design that matches the claim:

- Global resemblance uses the whole conserved background and no disease-marker selection. Cohort centring changes the question to relative differences; name which one is asked.
- Program and family scores use one contribution per independently resolved unit. Select coverage gates and member policy before scores exist.
- Specificity panels are selected on human training patients only and frozen before any model value is attached. Reused hold-outs are internal assessments, not external validation.
- State mapping freezes labels, role budgets and the cell pool before fitting. Reference composition is part of the design, not a post-hoc explanation.

Completion: a config file with every setting, a note of which settings are sensitivity analyses rather than replicates, and no outcome-dependent selection.

## Run the measurement

Follow the module. **Hard gate.** Object-loading work runs in a verified **persistent-analysis** session under Slurm, with session name and job ID in the run record. Save plot-ready tables before discarding a provisional model.

Every measurement checks finite, nonnegative values, expected dimensions, unique IDs, unchanged order, complete pair counts and the stated unit. A parse does not validate the gene universe or the comparison.

Completion: the module's tables and checks exist, and every quoted value traces to one saved table.

## Calibrate the evidence

Use a null that matches the claim. Gene-label permutation destroys gene correspondence; orthogroup-block permutation preserves family co-variation; bootstrap gives a feature-sampling interval, not a p-value. Role or state permutation tests label organisation, leave-one-library-out tests winner stability, and split-half by source study estimates reliability. See [calibration nulls](references/methods/calibration-nulls.md).

Report the effect with its null mean, standard deviation or interval. A p-value describes the exchangeability unit, not biological replication. Source confounding, tissue composition, developmental stage and library chemistry survive every permutation.

Null definitions and permutation units are Ethan's decisions. Treat an unaccepted null as provisional.

Completion: a null table with definition, seed, draws, effect, null summary and empirical p-value or interval, plus what the null does not test.

## Verify and record

Write one claim-check script that recomputes every number quoted in the narrative from the accepted result tables and fails when the narrative changes. Keep one record per substantive run: seed, parameters, inputs, checks, git commit and working-tree status, persistent session, Slurm job ID and limitations. Record a failed check as a rejection with its reason.

Completion: the claim check passes against the accepted tables and every run record names its inputs, settings and job.

## Report within the claim

Use the wording the row licenses.

| Say | Not |
| --- | --- |
| measurable in the model | conserved function |
| relative resemblance under this metric | models the disease |
| associated with the disease relative to these projects | disease-specific biomarker |
| state-level transcriptional correspondence | lineage conservation |
| annotation overlap | shared mechanism |
| does not prioritize the disease | no relevance |

Name the comparison set, aggregation and unit in every claim; captions state what a weight, score or rank is. Keep normal-tissue, lineage, composition and technical explanations as alternatives, not mechanisms. Use **scientific-report-writing** for the paper-style report.

Completion: every claim maps to a row, a method, a comparison set and a limitation; every caption states its unit.

## Decision request

1. Which claim rows and methods the project needs.
2. Orthologue mapping policy, coverage gates and whether an accepted audit is reused.
3. Human references, comparator projects, normal and non-neural controls, and role budgets.
4. Scoring unit, feature background, aggregation and quantification.
5. Specificity targets, panel selection rule, panel sizes and hold-out status.
6. Null definitions, permutation unit and acceptance rule.
7. Sensitivity panel and the support/against rule.
8. Whether the result replaces or qualifies an accepted conclusion.

Stages that depend on an unanswered item pause; independent audits and provenance work continue.

## Extend the skill

Add a method only after a completed, checked run, never from a package manual. Create `references/methods/<method>.md` with its claim, inputs, decisions, procedure, checks, outputs, wording and observed failures. Add one row to the claim table; add a description trigger only if the method introduces a new question. Link **orthologue-coverage** and [calibration nulls](references/methods/calibration-nulls.md) instead of repeating them. Add a compact pattern to the [worked example](references/worked-example.md), update the README row and validation record, and ship tests with any code helper.

Completion: the new module, table row, worked pattern, README entry and validation note all exist and every pointer resolves.

## Gotchas

- A numeric orthologue support score is not a confidence rank; a new analysis reopens it.
- A many-to-many projection is a common-axis average, not gene-specific correspondence; several model genes can share one human profile.
- One model gene contributes once per signature; one family once per background. Expanded families can change a marker's meaning.
- Rank correlation is relative; centring across model samples or cohorts changes the question. A human-only benchmark does not calibrate cross-species ranks.
- A TCGA project is not normal tissue; human disease association does not establish tumour specificity or mechanism.
- Panels selected on all patients and evaluated on reused test patients are internally assessed, not validated.
- A family-level match is not gene-level equivalence; a dominant copy can carry most family RNA while peers do not co-vary.
- Single-cell role is often confounded with source study. Permuting labels cannot separate disease from study, and reference composition can change the winner. Normal model cells can show the same disease affinity without tumours; balanced sampling estimates representation, not abundance.
- Library chemistry, signature provenance and shared human representations bound every score; local copies of one archive are one source, and annotation transfer is not independent validation.
- Expression evidence alone does not identify a functional counterpart. Freeze any proposed proxy before evaluating the target disease.

## Validation

The skill is documentation-only and loads no research object; the persistent-analysis gate applies to analyses run under it, not to the skill itself.

Run the authoring checker and read the description cold against the trigger and near-miss prompts in [the validation record](references/validation.md). The checker is structural; it does not judge scope, prose or scientific validity. Cited numbers were checked against retained analysis records, not recomputed from raw data.

Completion: the checker passes, the validation record is dated, and the activation prompts are recorded.

## Related skills

Mapping and coverage are **orthologue-coverage**. Within-human reference representation is **reference-cluster-representation**; integration is **scrna-integration**; condition contrasts are **single-cell-differential-expression**. Figures use **single-cell-plot-style**, the narrative uses **scientific-report-writing**, and object-loading execution uses **persistent-analysis**.
