# Development validation

## 2026-11-30

Completed the coexpression-conservation run in the same analysis
(`/home/ebaird/RNA_and_ATAC/analysis/TCGA_analysis/`). The run used 8,705 fly
tumour cells and 8,000 neoplastic 10x cells from four held-out GBmap studies
(Couturier2020, Bhaduri2020, Wang2019, Wang2020; 2,000 each), with reciprocal
top-partner conservation at k=10 and a k=5/10/20/50 sweep. Persistent session
`tcga-human-relevancy-py4`, Slurm job 47532. No Neftel program passed the strict
rule: means were 0.511–0.578 against matched-null p95 ranges of 0.556–0.617. The
Beck cycling comparator passed at 0.666 but was equally high in normal neural and
breast malignant networks, so it is not disease-specific. The one-to-one mapping
sensitivity left every Neftel program unsupported. The claim check recomputed 26
quoted values (all pass), and the report checker passed at 4,500 words and 6
displays. Full provenance is in
`glioma_programs/coexpression_conservation/logs/conservation_run.json` and
`logs/plan.md`.

This validates the method implementation and the claim-check pattern, not a
biological conclusion. The negative result is conditional on the held-out study
selection, the 2,000-cell-per-study sample and the DIOPT ≥6 mapping.

## 2026-11-23

Added `references/methods/coexpression-conservation.md` from a provisional
CoCoCoNet-style pilot in the same analysis. The pilot loaded cell-level fly
tumour, human glioma, normal-neural, breast-malignant and Neftel objects in
persistent session `tcga-human-relevancy-py3` (Slurm job 46824; task
`01795426222362122974-2dbc3e08d28e4515bebbe8a2a5c87554`). Flying tumour
connectivity was strongest for Beck Cycling (AUROC 0.840), Neftel NPC2 (0.782),
NPC1 (0.767), Beck NSC-like (0.707) and Beck Neuron-like (0.705); MES1/MES2/AC/OPC
were near degree-only, and the seven-gene SCD family was below degree-only. The
human glioma and Neftel networks are circular because the programs are
human-derived; normal-neural and breast-malignant networks gave context-dependent
coherence. The pilot does not establish cross-species partner conservation or
disease-specific activation.

Functional test after the module addition: `python3
/home/ebaird/.config/opencode/skills/bioinformatics-skill-authoring/scripts/check_skill.py
skills/human-relevancy-evaluation`. Pass at 1,600 words, 12 sections, 12
reference pointers, 0 errors and 0 warnings.

Known limits of the new module: the independent human glioma network and the
cross-species partner-conservation statistic are still decisions; the pilot used
state-balanced cells, not full datasets; the human glioma/Neftel networks are
sensitivity-only.

## 2026-11-20

Converted from the completed fly neuroblast tumour versus human glioma analysis at
`/home/ebaird/RNA_and_ATAC/analysis/TCGA_analysis/` (2026-11-05 to 2026-11-17).
The source run included bulk pan-cancer ranking, conserved program and family
scoring, disease specificity, SAMap state mapping, calibration nulls, HPO/TCGA
annotation transfer and measurement audits. Accepted outputs and run records are
under `glioma_programs/`, `glioma_programs/calibration/`,
`glioma_programs/samap_followup/` and `disease_annotation_transfer/`.

Functional test:

```bash
python3 /home/ebaird/.config/opencode/skills/bioinformatics-skill-authoring/scripts/check_skill.py \
  skills/human-relevancy-evaluation
```

The checker is read-only and structural. It checked the frontmatter name and
description, name/directory match, local links, orphan references, placeholders,
OpenAI metadata, section count and completion criteria. Result: pass, with the
body below the 1,800-word checker ceiling and the description inside the
250–650-character authoring range. The checker does not execute analyses, judge
prose or validate scientific claims.

Citation check: an inline Python read of the retained tables and records
reproduced the quoted values, including:

Sources, under `glioma_programs/tables/` unless another path is given:
`direct_cancer_series_similarities.tsv`, `direct_cancer_human_benchmark.tsv`,
`family_program_group_audit.tsv`, `family_program_pair_audit.tsv`,
`family_agreement_rank_gaps.tsv`, `family_agreement_member_coexpression.tsv`,
`family_specificity_panel_summary.tsv`, `family_specificity_panel_validation.tsv`,
`family_specificity_families.tsv` and `gene_gap_gene_body_sample_summary.tsv`;
`glioma_programs/logs/samap_pilot_run.json`,
`glioma_programs/logs/samap_combined_input_checks.json`,
`glioma_programs/logs/gene_gap_run.json`, `glioma_programs/logs/gene_gap_library_inputs.json`
and `glioma_programs/logs/gene_gap_signature_sources.json`;
`glioma_programs/samap_followup/logs/homology_coverage.json` and
`followup_claim_checks.json`; `glioma_programs/calibration/tables/bulk_pairwise_null.tsv`
and the five `*calibration_record.json` files under
`glioma_programs/calibration/logs/`; `disease_annotation_transfer/logs/overlap_run.json`,
`disease_annotation_transfer/tables/tcga_orthogroup_null.tsv` and
`disease_annotation_transfer/logs/validation_checks.tsv`. Run from the analysis
root with pandas 3 and Python 3.12; the assertions listed below reproduce.

- 12 fly samples across six mapping/quantification specifications; BRCA/GBM/LGG
  series ranks 11–12/18–20/26–27; human benchmark 87.0% of 4,606 test patients.
- 4,497 eligible family groups; 16,351 supported pairs (11,244 same group, 3,906
  different, 1,201 unresolved); SCD fly/GBM/LGG ranks 0.905/0.934/0.975; Desat1
  share 91.6%, TPM peer rho 0.16 and CPM peer rho 0.70.
- 30-family test macro AUROC 0.999426 (GBM) and 0.999765 (LGG); minimum 0.987877
  and 0.996225 against PCPG (89 patients); SCD macro AUROC 0.923/0.984; fly
  length-adjusted panel means 0.375–0.392 and 0.367–0.396.
- SAMap pilot 20,705 cells, 781,107 graph edges, 27,228 represented genes,
  338,910 homology edges, 9,748 fly and 17,480 human genes; 14 follow-up variants;
  winner tallies 11/12, 12/12 and 9/12.
- Calibration records: 1,000 bulk gene/block permutations; 1,000 SAMap label
  permutations and 100 split-halves; series-level z ranges 3.2–3.9, 7.4–7.9,
  7.4–9.3 and −6.9 to −7.9.
- Annotation transfer: 6,441-gene background, 10 programmes, 31 TCGA signatures,
  3,632 HPO terms in 25 branches; glioma ranks 1–14 of 31, block-null median 7–9,
  95th percentile 21–23, empirical p 0.066–0.759.
- Measurement audit: 300 genes from 1,650 eligible; final exonic-coverage quintile
  16.8–24.2%; last/first ratio 1.00–1.96; Neftel CSV matched three byte-identical
  archives; four Beck columns matched published Table 2b.

No research object was loaded and no derived analysis table was written. This is
a file-utility exemption: no Slurm job or persistent-analysis session was needed
for the documentation and citation checks.

Activation prompts, read cold against the description:

- Triggers: “Is this fly neuroblast tumour model relevant to human glioma?”;
  “How should we test whether a new animal model resembles a human disease?”;
  “Add a network method to the human relevancy evaluation.”
- Near-misses: “Annotate the clusters in this human glioma dataset.”;
  “Integrate these two human scRNA-seq batches.”; “Audit orthologue coverage for
  this signature.”

The description names the non-human-model/human-disease product, the method
branches and the `Use when` cases. The near-misses belong to
`seurat-qc-clustering`, `scrna-integration` and `orthologue-coverage`; the
description returns orthologue-only and within-human work to them.

Installation:

```bash
./sync_skills.py install
./sync_skills.py check
```

Both discovery roots report `human-relevancy-evaluation` as `linked`; the old
`samap-alignment` links were removed.

Known limits:

- The checker validates package structure, not whether the skill selects the
  right method on a new dataset.
- Activation was assessed by one reader against six prompts, not by a multi-model
  benchmark.
- Cited numbers were checked against retained records, not recomputed from raw
  data.
- The skill ships no analysis code, so the synthetic-fixture step does not apply;
  the persistent-session gate applies to analyses run under the skill.
- The worked example is dataset-specific and does not establish a general
  biological conclusion about fly tumours or glioma.
