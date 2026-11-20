# Measurement audits

Purpose: establish whether the input measurement can carry the claim. An audit does not improve a score; it bounds what the score can mean.

## Signature provenance

Verify every signature entry against the published supplement: membership, order and column identity. Record the source URL, retrieval date, checksum and workbook properties. Local copies that are byte-identical are one source, not independent evidence. A workbook that matches a local archive does not establish pristine publication provenance.

Check whether the available table is the published version or an intermediate. If fresh retrieval is unavailable, retain the limitation in the run record. A verified transcription is not a verified biological signature.

## Library chemistry and quantification

When the model library preparation is undocumented, inspect what the data can establish:

- read length and pairing from BAM headers and a raw-read prefix;
- exonic coverage across gene bodies, with within-gene normalization and equal weighting across selected genes;
- the fraction of exonic bases in the final coverage quintile and the last-to-first quintile ratio;
- mapping quality, CIGAR contribution and exclusion of multi-mapping reads;
- BAM size, modification time, header and index hashes, and selected-stream hashes.

Broad coverage supports a conventional RNA-seq interpretation. It does not identify the kit, isoforms or effective lengths. Keep a count-only sensitivity beside the exon-length-adjusted view; call the adjustment approximate.

Do not call TPM counts or log a matrix without documenting the transformation. Do not replace a missing mapped matrix with a different quantification.

## Gene-gap decomposition

Decompose a score gap into additive per-gene contributions on the fixed background. Weight human patients equally within a project, keep model samples individual and summarize descriptively. Report the concentration of positive contributions, the fraction of the signature affected and leave-one-gene-out ranges.

A contribution is a correlation diagnostic, not a fold change, causal effect or mechanism. A median-partner projection is a sensitivity; it does not inherit the validation of the primary mean projection.

## Targeted omission

For an ambiguous family or a small set of candidate copies, omit the units, rerank the remaining features within each sample, refit references and recompute the affected scores. Report the global correlation change, individual project rank changes and the signature-specific change.

Do not delete candidates, adopt a shorter signature or select a functional proxy from the omission result. Keep the accepted baseline unchanged and label the analysis post-hoc.

## Checks

- Hashes, URLs, retrieval dates and workbook properties reproduce from the record.
- Signature membership and order match the published supplement.
- BAM/coverage summaries reproduce from the selected regions and stated normalization.
- Gene-gap contributions sum to the score gap at the documented precision.
- Concentration, leave-one-out and omission ranges reproduce from saved tables.
- Upstream accepted outputs retain their hashes.
- Any script that reads a research object runs in a verified persistent session; table-only audits state the file-utility exemption.

## Reading

| Pattern | Supported reading |
| --- | --- |
| Signature matches the published supplement exactly | Provenance verified for this archive |
| Library coverage is broad but the kit is unknown | Conventional RNA-seq is plausible; length adjustment is approximate |
| A few genes carry most of a gap | The score is concentrated; individual-gene influence is high |
| Omitting an ambiguous family changes one signature but not the global ranking | Local influence, limited global effect |
| A targeted omission changes the winner | The result depends on an unresolved mapping choice |

Name the audit, the verified object and the remaining uncertainty in every claim. A measurement audit supports interpretation; it is not a validation of disease relevance.
