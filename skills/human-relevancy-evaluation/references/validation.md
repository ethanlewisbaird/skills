# Development validation

## 2026-11-20

Converted from the completed fly neuroblast tumour versus human glioma analysis at
`/data/ebaird/RNA_and_ATAC/analysis/TCGA_analysis/` (2026-11-05 to 2026-11-17).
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

The description names the non-human-model/human-disease product, the six method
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
