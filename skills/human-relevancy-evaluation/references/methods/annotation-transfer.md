# Disease and phenotype annotation transfer

Claim: model perturbation genes overlap human disease or phenotype gene sets beyond the conserved expressed background. The result is annotation over-representation, not a tumour-versus-normal effect or independent validation.

## Contract

- Model contrasts with a documented model, covariates and direction. Record the source table and whether the contrast is genotype-versus-genotype, treatment-versus-control or collection-method-confounded.
- Pinned human gene sets with release, URL and checksum. A disease-signature collection may share the same expression representation as the bulk comparison; state that dependence.
- An accepted orthologue projection and the conserved expressed background used by the other relevancy analyses.
- A membership table that maps every model gene to every qualifying human partner.

Exclude contrasts whose design cannot answer the question. A comparison between collection methods or between driver systems is a technical or system contrast, not a disease-relevant genotype effect. Split each retained contrast by direction at the pre-specified FDR.

## Test overlap

Use a competitive hypergeometric test over the conserved background: the model gene set is the draw, the human annotation set is the success category, and the background is the expressed conserved universe. Report the odds ratio, overlap count, set sizes and p-value. Keep the direction of the contrast.

Rank the target disease across all human sets. Calibrate that rank with an orthogroup-block permutation that preserves family co-variation; a gene-label permutation would destroy the mapping structure and answer a different question. Record the draw count and seed.

Correct for the number of contrasts, directions and annotation sets in the stated multiplicity family, or report the analysis as descriptive. Do not promote a single nominal result after inspecting the panel.

## Annotation structure

Assign terms to top-level branches by a stated rule, such as the first asserted `is_a` parent. Terms with multiple parents can belong to more than one branch; retain both the full-term and branch-level views. Restrict sets to a usable size range before testing and record the excluded terms.

HPO and disease-signature collections answer different questions. A phenotype term is not a disease cohort; a TCGA signature is not a normal-tissue contrast.

## Checks

- Set sizes, background size, overlap counts and odds ratios reproduce from saved tables.
- Every tested model set maps to the accepted background; no unmapped gene is silently dropped.
- Excluded confounded contrasts are absent from the tested set.
- The null table has one row per tested program, the stated draw count and a p-value in [0, 1].
- Branch membership and multi-parent terms reproduce from the pinned ontology.
- The human set membership and order match the pinned release.
- Upstream expression and mapping outputs are unchanged.

## Reading

| Pattern | Supported reading |
| --- | --- |
| Target annotation ranks high but the block null also ranks it high | Broad overlap; not target-specific |
| Target ranks first with an empirical p-value near the boundary | Weak annotation evidence; report the interval and the null distribution |
| Several unrelated disease sets rank above the target | Annotation overlap is not disease-specific |
| Phenotype branches show no consistent enrichment after correction | No supported phenotype transfer |

Name the model contrast, human set, background, direction and multiplicity rule in every claim. Do not describe annotation overlap as a mechanism, a tumour-suppressor effect or independent validation of the bulk or single-cell result.
