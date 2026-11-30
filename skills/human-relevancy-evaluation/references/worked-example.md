# Worked example: fly neuroblast tumours versus human glioma

Completed 2026-11-05 to 2026-11-17 at
`/data/ebaird/RNA_and_ATAC/analysis/TCGA_analysis/`. This is a pattern
reference, not a reusable result: its reference choices, thresholds and
comparators were dataset-specific and went through Ethan's decision protocol.

## Layout

| Path | Content |
| --- | --- |
| `code/01_validate_inputs.R` | Input recovery, sample alignment and count checks |
| `glioma_programs/code/23_score_shared_programs.R` | Uncentred conserved-program scoring and human validation |
| `glioma_programs/code/35_score_family_programs.R` | OrthoDB family aggregation and member sensitivity |
| `glioma_programs/code/39_compare_direct_cancers.R` | Direct pan-cancer rank similarity and human benchmark |
| `glioma_programs/code/44_audit_family_agreement.R` | Family abundance agreement and member coexpression |
| `glioma_programs/code/47_assess_family_specificity.R` | Training-only pan-cancer specificity panels |
| `glioma_programs/code/29_audit_gene_gaps.R` | Additive gene-gap decomposition |
| `glioma_programs/code/42_audit_scd5_influence.R` | Targeted ambiguous-family omission diagnostic |
| `glioma_programs/calibration/code/01_calibrate_bulk.py` | Gene, block and bootstrap nulls for the bulk ranking |
| `glioma_programs/calibration/code/02_calibrate_samap.py` | Role/state permutations, leave-one-library-out and split-half |
| `glioma_programs/samap_followup/code/05_reference_sensitivity.py` | Variant fits and role scoring |
| `glioma_programs/samap_followup/code/27_run_neftel_reference.py` | Two-role and three-role Neftel fits on the cached graph |
| `disease_annotation_transfer/code/02_test_overlap.py` | HPO and TCGA overlap with an orthogroup-block null |
| `glioma_programs/logs/*_run.json` | Per-run records with seed, job/task IDs, git state and checks |

## Numbers that validated the patterns

| Pattern | Observed numbers |
| --- | --- |
| Conserved bulk background | 6,441 expressed conserved genes; 33 TCGA projects; 9,210 joined patients; 4,606 held-out patients |
| Direct resemblance | All 12 primary fly samples favoured BRCA over GBM and LGG across six mapping/quantification specifications; series ranks BRCA 11–12, GBM 18–20, LGG 26–27 |
| Human-only benchmark | Correct project first for 87.0% of held-out patients (GBM 98.7%, LGG 89.3%, BRCA 85.0%) |
| Program measurement | Six Neftel lists retained 14–26 human markers and 14–23 OrthoDB groups; projected scores tracked full native scores at rho 0.74–0.94 in held-out GBM/LGG patients |
| Family measurement | 4,497 groups; 16,351 supported pairs; 11,244 same-group, 3,906 different-group and 1,201 unresolved pairs |
| Family agreement and copy deployment | SCD family rank 0.905 in fly, 0.934 GBM and 0.975 LGG; Desat1 supplied 91.6% of fly family RNA; its TPM peer rho was 0.16 (leave-one-series-out −0.03 to 0.33) versus about 0.70 using CPM |
| Specificity | GBM panel macro AUROC 0.9994, LGG 0.9998; minimum 0.9879 and 0.9962 against PCPG (89 test patients); SCD 0.923/0.984; weakest LIHC 0.546/0.828 |
| Specificity validation | 68,200 detailed family AUROCs, 744 panel AUROCs, 110,808 specimen-level scores and 888 summaries recomputed; patient/project alignment and tie/constant/shuffled fixtures passed |
| SAMap graph reuse | 27,228 genes and 338,910 homology edges; 9,748 fly and 17,480 human genes; reloading reproduced every count without BLAST |
| SAMap pilot | 20,705 cells (8,705 fly + 12,000 human); 781,107 cell-graph edges; 14 sensitivity fits plus 2 Neftel fits reused the graph |
| SAMap state tallies | Progenitor to normal neural 11/12 settings; metabolic to breast 12/12; stem-like to breast 9/12 (glioma 2, medulloblastoma 1) |
| Calibration | Bulk: 1,000 gene and block permutations; SAMap: 1,000 label permutations and 100 split-halves; series-level BRCA−GBM z = 3.2–3.9, BRCA−LGG z = 7.4–7.9, GBM−LGG z = 7.4–9.3, BRCA−TGCT z = −6.9 to −7.9 |
| Annotation transfer | 3,632 HPO terms in 25 branches; 31 TCGA signatures; 10 model programmes; glioma rank 1–14 of 31 against a block-null median of 7–9 and 95th percentile 21–23; empirical p = 0.066–0.759 |
| Coexpression conservation | Reciprocal top-partner conservation in 8,705 fly tumour cells and 8,000 held-out human glioma cells (four 10x studies), k=10 with a 5/10/20/50 sweep. Beck cycling passed at 0.666 but was equally high in normal neural (0.608) and breast malignant (0.643) networks; no Neftel program passed (0.511–0.578 against matched-null p95 0.556–0.617). One-to-one mapping: MES2 0.680 against p95 0.691–0.698. |
| Measurement audit | 300 genes from 1,650 eligible; final exonic-coverage quintile 16.8–24.2%; last/first ratio 1.00–1.96; the Neftel CSV matched three byte-identical archives for all lists; four Beck columns matched published Table 2b exactly |

## Failures that became the gotchas

- String-typed fly states and concatenated four-role labels disappeared from the
  combined SAMap object, producing `KeyError` at export; casting to `category` fixed it.
- `08_medulloblastoma_comparison.py` reused the global name `aliases`, replacing the
  FlyBase dictionary a later script read; scoped names and a local rebuild fixed it.
- SAMap 3.0.1 with pandas 3 selected integer labels as positions; an explicit `.iloc`
  patch plus isoform, paralogue and shuffled-order fixtures fixed it.
- Recomputing the default UMAP reproduced exactly within a session but differed from
  the stored embedding when spectral initialisation fell back to random; coordinates
  are saved and the initialisation is stated in the caption.
- The TCGA matrix mixed 29 numeric IDs with 20,502 symbols; namespace inspection and
  a pinned HGNC resolver were needed before any join. Resolved exclusions: 652
  unresolved/ambiguous, 90 duplicate assignments and 3,953 incomplete rows.
- A direct-cancer run hit a median integer/double summary-type mismatch after the
  correlations; the summary type was corrected before accepting tables.
- A family-specificity task caught missing fly matrix rownames before scoring; the
  initializer was corrected and the live rownames repaired without reloading Toil.
- The first family-specificity worker expired at its Slurm time limit; the successor
  reproduced the accepted human and fly ranks within 6.7e-16 before reuse.
- SCD TPM coexpression (rho 0.16) and CPM coexpression (about 0.70) disagreed; the
  normalization is named beside every coherence estimate.
- Normal fly cells showed the same glioma affinity without tumours, and single-cell
  role was completely confounded with source study; both bound the disease-specific
  reading of the SAMap weights.
- The first coexpression network used the same human glioma cells that defined the
  programs, producing near-perfect AUROCs. Normal-neural and breast-malignant
  networks were needed to show that the fly pattern was context-dependent.
- Local Neftel archives were byte-identical copies of one source, and the workbook
  was smaller than the PMC listing; this verifies transcription, not pristine
  publication provenance.
- Omitting the six ambiguous OPC units changed the broad correlation by at most
  0.002470 and a project rank by at most three places, while affecting the OPC score
  more; the diagnostic is reported separately from the accepted mapping.

## Overall boundary

The package supports measurable conserved programs, partial family-level abundance
agreement, no preferential global glioma ranking under the tested representation,
state-dependent single-cell correspondence that is not glioma-specific, weak
annotation specificity, and no partner-level coexpression conservation for the
Neftel programs. It does not establish or refute a glioma-specific mechanism,
and the bulk, single-cell and annotation results are not independent replicates.
Detailed evidence and run records remain in the project `README.md`, `tables/`,
`logs/` and the cited scripts.
