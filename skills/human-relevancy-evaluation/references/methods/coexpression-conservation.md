# Coexpression conservation

Claim: a disease-associated gene set retains coexpression structure within the
model and within an independent human context, beyond node degree. The result is
module-level co-variation, not disease-specific activation or functional
equivalence.

## Contract

- Within-species expression matrices with a fixed gene background. State whether
  the unit is a bulk sample or a cell, and keep bulk and cell-level networks
  separate.
- Gene sets fixed before network inspection. Intersect members with assayed genes
  and report coverage; a set with fewer than about ten assayed genes is limited.
- An independent human network that did not contribute to gene-set selection.
  The derivation dataset is circular and is a sensitivity only.
- An accepted cross-species mapping policy from **orthologue-coverage**.
- A normal or non-neural comparator when specificity is claimed.

## Build networks

Normalise within each species, then compute Spearman correlation across samples
or cells. Standardise genes and remove zero-variance features. Cell-level
networks use the state-balanced cells; bulk networks use independent samples.
A bulk network with few samples is underpowered even when the human network is
large.

Compute total connectivity per gene as the sum of its correlations with all
genes. This is the degree-only baseline; a gene set that scores no better than
degree is not a module.

## Connectivity

For each gene set, score each gene by its mean correlation to the set members,
excluding self-correlation. Summarise with AUROC and AUPRC. Draw random gene
sets of the same size from the network background, using a recorded seed, and
report the empirical p-value, set size, coverage, degree-only AUROC and the
difference.

A set with two human genes cannot support a connectivity claim. Report it as
limited rather than forcing a value.

## Cross-species conservation

For each model gene, take its top coexpression partners in the model network,
map them to human partners under the accepted policy, then score human genes by
their coexpression with the human orthologue or orthologues. Compute the AUROC
of the mapped partner set, average over model genes and report the number of
genes contributing. Use the independent human network as primary; the
gene-set derivation network is a circular sensitivity.

## Independent contexts

Do not use the same human dataset that defined the gene set as the only human
network. Normal neural, non-neural malignant and external brain networks bound
specificity. A program that coheres in every context is not disease-specific; a
program that coheres only in the target context is a candidate, not a mechanism.

## Checks

- Coverage, set size, zero-variance filtering and self-exclusion.
- Degree-only AUROC and the set-minus-degree difference.
- Random-set seed, draw count and empirical p-value.
- Provenance of every independent human network and its separation from the
  gene-set derivation data.
- Cross-species mapping coverage and the number of partner genes per model gene.
- Recompute the table from saved matrices; name the persistent session and Slurm
  job in the run record.

## Reading

| Pattern | Supported reading |
| --- | --- |
| Strong connectivity in the model and an independent human context, above degree | Module co-variation across species |
| Strong in the model, weak in the independent human context | Context-dependent or model-specific coexpression |
| Strong only in the gene-set derivation network | Circular; no conservation evidence |
| Strong in normal or non-neural comparators too | Not disease-specific |
| Small set or low coverage | Limited; no module claim |

## Gotchas

- The gene-set derivation dataset is circular as a validation network. Its
  near-perfect AUROC is expected and is not a result.
- Cell-level balanced sampling estimates representation, not abundance; bulk
  networks can be underpowered.
- Degree bias can produce apparent connectivity. Always report the degree-only
  comparison.
- A family with two human genes cannot support module connectivity.
- Coexpression is not activation, function, causality or disease specificity.
- Gene-set membership and the network background must be fixed before looking
  at the connectivity result.
