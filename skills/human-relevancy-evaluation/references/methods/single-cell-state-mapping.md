# Single-cell state mapping with SAMap

Claim: state-level transcriptional correspondence between model and human cells. The product is a checked joint graph and state-by-reference tables; lineage, malignancy and disease identity are separate claims.

## Contract and decisions

Each side needs a sparse cells-by-genes count matrix, unique cell and gene IDs, a protein FASTA and a gene-to-protein map. Export the native matrix with its metadata in one order and assert the order after reload.

Take these choices through Ethan before fitting: comparator roles, reference sources and role budgets, count-versus-TPM scale and transformation, mapping policy and coverage gates, stage/donor inclusion, and any sensitivity panel that supports a claim. Four choices decide most outcomes:

- **Comparator set.** A two-role normal-versus-disease fit forces a winner; add an unrelated malignant role when specificity is the question.
- **Scale.** Feed native counts; treat TPM as a documented deviation with its own sensitivity.
- **Gates.** State primary-only, stage and donor rules and the metadata behind them.
- **Aggregation.** Choose the role-level and nearest-class views before results.

Record each answer and rationale in the analysis narrative or run record. Resolve feature IDs against a pinned annotation release and write a gene-level audit of retained, unresolved, ambiguous and duplicate resolutions; noncoding features and transgenes are coverage limits. Use **orthologue-coverage** for the mapping audit rather than duplicating it here.

Completion: each choice has a recorded answer, and every matrix passes ID, order and scale checks.

## Prepare the human references

Build each human reference role as an annotated slice with `reference_role`, `donor`, `source_study` and a fine state label, audited before use. Select and freeze cells before examining cross-species agreement. Give each role its intended budget; equal cell counts per role are a design choice, not an estimate of abundance.

Keep primary tissue separate from cultured material. Use source-qualified donor IDs because cohort namespaces differ. A standard `sample` field that is mostly unknown is not a patient identifier.

## Reuse or build the homology graph

Prefer graph reuse: the fitted object stores the padded graph in `adata.varp["homology_graph"]` with its edge count, and reloading it skips BLAST for every new reference fit. The padded graph covers all represented genes while `uns["homology_gene_names_dict"]` can describe only the initial match, so rebuild the species lists by splitting the graph's `var_names` prefix.

Build a new graph only when no accepted one exists: a broad bidirectional protein search (BLASTP, e-value 1e-6, one HSP per pair, target cap), coarsen isoforms to genes by maximum weight, and report hit counts and cap saturation. The search gives candidate coverage. Report SAMap's own reciprocity and relative filtering separately from the search settings.

Completion: edge and species-gene counts match the stored graph's shape, and a reuse check reproduces the stored edge count.

## Fit the per-species manifolds

Run SAM per species on native counts: cell-median sum normalisation, log, high-expression threshold 0.96, minimum expression 1, StandardScaler, 100 PCs, k = 20, 3,000 weighted genes. Seed `np.random` and the SAM `seed` argument together. Cast every label SAMap must retain to `category` first; SAMap's concatenation copies only category-dtype columns.

Completion: both manifolds fit with finite values and unchanged cell IDs.

## Run the joint alignment

Use `SAMAP(sams, gnnm=(matrix, gns, gns_dict), save_processed=False, backend="cpu")`, then `run(n_iterations=3, cross_species_k=20, ncpus=..., umap=False)` unless a projection was requested. Budget minutes per fit at 10–20k cells.

Assert that `n_obs` equals the sum of both inputs, the connectivity matrix is finite and nonnegative, and the combined metadata carries the species-prefixed labels.

Completion: the joint graph passes those checks and its edge count is recorded.

## Score

For each query-species cell, sum its cross-species edge weight into each reference role and divide by crossK. Report per sample × state means and keep per-library values visible.

Three views answer different questions:

- **Role weights**: which reference role dominates.
- **Fine classes**: nearest author state or cell class via `get_mapping_scores` with the fine label, which can contradict the role winner.
- **Per-cell composition**: each cell's neighbour fractions. Cells usually sit on a simplex edge, so a state mean is not a typical cell.

Completion: role, fine-class and, where requested, per-cell tables exist for every accepted fit with every key present.

## Reference-composition sensitivities

Hold the pools frozen and change one thing per refit: subsample seed, state balance, one disease cohort at a time, cycle-matched strata, homology policy, gene universe, or a comparator added or removed. Give each role an equal role budget and let each script reuse variants whose run record says `complete`.

Run the two-role forced choice and the three-role comparator fit as a pair and report where the winner changes. Add non-tumour controls when claiming disease specificity: same-lineage normal tissue and, where available, non-neural malignant cells. Normal model cells can show the same human-disease affinity without tumours; that result bounds the claim.

Completion: the sensitivity table spans the pre-specified settings, and the narrative states which conclusions survive and which depend on composition.

## Optional joint UMAP

The joint graph supports a descriptive 2-D projection. Compute it from `obsp["connectivities"]` with SAMap's `run_umap()` or `sc.tl.umap`, colour once by species/reference role and once by query state, and save the coordinates so a recolour never needs a refit.

State the initialisation in the caption. Spectral initialisation can fail on stitched graphs and fall back to random, and that fallback layout differs from an explicit random start. Identical settings reproduce exactly; compare settings with Procrustes correlation and 30-NN overlap against the accepted layout, varying `min_dist`, `maxiter` and `spread`, then name the one the figure uses. Keep per-library facets where library identity may matter. Read the layout as a projection; the weight and composition tables remain the evidence.

Completion: coordinates are saved, initialisation and parameters are stated, and the caption says the layout is a projection.

## Method-specific checks

- Finite/nonnegative graph, expected cell counts and metadata alignment.
- Unique cell and gene IDs; count scale and order.
- Role budgets and per-library cell counts.
- Combined metadata retains the prefixed labels SAMap needs.
- Gene universe, matched-gene counts, label values and excluded clusters or samples are recorded across runs.
- Recomputed weights reproduce the accepted tables from persisted objects.
- Calibration is specified separately in [calibration nulls](calibration-nulls.md); role permutation does not remove source-study confounding.

## Reading

| Pattern | Supported reading |
| --- | --- |
| One role leads consistently across libraries and sensitivity settings | State-level correspondence under this reference design |
| Winner changes with reference composition | The result is composition-dependent |
| Normal model cells show the same disease affinity | The affinity is not tumour-specific |
| Role and fine-class views disagree | The coarse role averages over distinct states |

Name the reference roles, budgets, mapping policy and weight definition in every claim. Do not call a weight a probability, a lineage assignment or a malignant-program validation.

## Gotchas

- **Label contract.** SAMap's `_concatenate_sam` copies only `category`-dtype obs columns, so cast labels and assert the prefixed columns exist.
- **Shared-interpreter collisions.** Scripts that define `aliases`, `source` or `counts` in `.GlobalEnv` overwrite one another; scope names and rebuild dictionaries locally.
- **Pandas 3 indexing.** SAMap 3.0.1 coarsening treats integer labels as positions; install the explicit `.iloc` compatibility patch and validate it on isoform, paralogue and shuffled-order fixtures.
- **Padding.** Check the graph's shape and the saved `uns` dictionary independently before reuse.
- **Memory.** Gene–gene correlation streams above roughly 2 GB; size the allocation for long fits.
- **Determinism.** A fixed seed reproduces an identical graph; UMAP coordinates vary with initialisation.
