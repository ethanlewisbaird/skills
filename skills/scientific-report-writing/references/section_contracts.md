# Section contracts

Use these contracts twice: to diagnose a section before rewriting it, and to accept
the rewritten section afterwards. They state what each section must do for a reader
of an analysis report. They do not set a length or a target number of paragraphs.

| Position | Job | Depends on | Fails when |
| --- | --- | --- | --- |
| Summary | Compress the question, approach, main finding and bound into one paragraph | Settled Results and Limitations | It opens with background, lists every result, or claims more than Results supports |
| Results | Establish the claims as an argument, one subsection per claim | Figures, tables, accepted analyses | It follows workflow order or figure order, narrates attempts, or reports implementation checks as findings |
| Limitations | State only the limits that change how a result is read | Settled Results and the design | It itemizes self-criticism, repeats caveats, or introduces a new explanation |
| Methods | Let another analyst judge validity and repeat the analysis | Procedures actually run and the technical record | A method first appears in Results, or Methods carries results, interpretation or defence |

## Summary

**Job.** Let a reader who will not read the Methods state the question, what was
done, what was found and what it does not establish.

**Meets the contract when** one paragraph runs question → data and approach → the
one to three findings that carry the answer → the bound. Each finding carries its
direction and magnitude and its comparison, in units the reader can judge. The
opening sentence names the scientific problem, not a software package or a workflow
stage.

**Fails when** it spends its space on generic background, lists datasets or every
metric, reports a P value as the finding, uses "novel" or "powerful" in place of a
result, or ends on a promise. A summary sentence is not allowed to be stronger than
the Results sentence it compresses.

## Results

**Job.** Establish each claim from evidence, in the order a reader needs to accept
the overall answer.

**Shape.** One subsection per claim. The heading states the supported finding. A
typical subsection is three to six paragraphs; the count follows the claim, and a
one-paragraph subsection is acceptable when the claim is simple. A subsection far
outside that range usually has a move missing, split or duplicated.

**Paragraph moves.** Each subsection opens with the question or comparison that
makes the analysis necessary, then states what was compared, then gives the
observation, then says what it establishes:

| Move | Content | Example shape |
| --- | --- | --- |
| Why | The question this comparison answers, stated for a reader who knows the biology | "Whether NW cells remain distinct after cell QC is separate from whether they separate before it." |
| What | The analysed unit, groups and n, in one or two sentences | "The same 15,253 singlets were projected onto the fixed reference (43,777 cells, 16 labels)." |
| Observation | Direction, magnitude and uncertainty, with the display cited | "NW retained 89.0% of called cells versus 84.2–89.0% in the other samples (Figure 2)." |
| What it establishes | The bounded inference, stated explicitly when it is not obvious | "The separation predates cell removal, so filtering does not explain it." |

Later paragraphs sharpen the finding, separate related findings, or show what a
comparison distinguishes. They still lead with their message rather than with the
procedure that produced it.

**Claim types.** Match the verb to the evidence:

| Claim | Required support | Not sufficient |
| --- | --- | --- |
| Description | Counts, distribution or summary with its denominator | A single example or a visual impression |
| Comparison | Group sizes, effect size and direction, uncertainty, test where used | A rank or percentage without its comparison |
| Association | A stated unit and a design that separates the groups | Correlation alone, or a sample-level covariate confounded with condition |
| Correspondence | A validated mapping or marker set, with precision or concordance | Visual similarity between embeddings |
| Absence | A stated detection limit or coverage gate | A missing cluster or a non-significant test |
| Mechanism | An intervention or a design that discriminates the mechanism | A pathway enrichment or a plausible story |

**Weak and strong openings.**

| Weak | Why | Strong |
| --- | --- | --- |
| "We next investigated sample separation." | Procedural, no finding | "NW separation persists after cell QC and PCA refitting." |
| "Figure 3 shows the UMAP." | Panel narration | "The four samples occupy shared states, with NW enriched in label 14 (17.6% versus 0.9% in flp; Figure 3)." |
| "The data were processed with Seurat." | Method in Results | "After SCTransform normalisation and 20 PCs, NW cells had 88.0% NW neighbours." |
| "This was verified and confirmed." | Implementation check | Report the result the check protects, or leave the check in the record. |

**Interpretation.** One bounded interpretive sentence is allowed where the
inference does not follow from the observation alone. Separate the observation from
the interpretation in the sentence structure: "X was observed; this is consistent
with Y, but Z was not measured." Do not import literature context, mechanism or
speculation into Results.

**Negative and disagreeing results.** Report a null, negative or unexpected result
when it bears on the argument, with its number. When two metrics disagree, say what
each captures; do not let the favourable metric stand for the whole comparison.
Report an expected comparison even when it does not favour the analysis.

## Limitations

**Job.** Bound the conclusions without undermining them.

**Meets the contract when** each paragraph names a limit that changes how a result
is read, the claim it bounds, and the direction of the uncertainty. Design limits
(replication, confounding, one biological pool), measurement limits (classifier
validity, ambient estimate, mapping precision) and unresolved analysis questions
are the usual categories.

**Fails when** it lists every caveat already stated in Results, itemizes
self-criticism, introduces a new result, or ends on a plan or a promise. A limit
that would contradict a headline claim means the claim is too broad; narrow the
claim in Results instead of adding the limit here.

## Methods

**Job.** Let a sceptical analyst decide whether the results are valid and repeat the
analysis.

**Order.** Data and samples → processing and quality control → statistical analysis
→ software and reproducibility. Use a subsection only where a distinct procedure
needs its own description. The order may follow the design rather than the order of
the Results subsections, but every Results subsection must map to a Methods
subsection.

**Required content.**

| Item | What to state |
| --- | --- |
| Data | Source, version or accession, sample identifiers, and what was measured |
| Samples and units | Biological pools, captures, cells and the unit of replication; n per group |
| Inclusion and exclusion | Cell QC, doublet removal, feature filters, and what was excluded |
| Processing | Normalisation, feature selection, PCs, integration and clustering settings that affect interpretation |
| Annotation | Reference, label-transfer method, marker rules and validation status |
| Statistics | Test, effect size and interval, multiplicity family, software and version |
| Selection | Choices made after looking at the data, and the alternative considered |
| Software | Package and version for each analysis; container or environment reference |

**Fails when** a method first appears in Results, a parameter is missing that the
reader needs to judge validity, interpretation or defence of a choice appears, or a
sensitivity result is used as a method description. Commands, paths, job IDs and
exhaustive parameter inventories belong in the README and run records; the Methods
cites that record rather than copying it.

## Figure and table captions

A caption makes the display readable without the Results paragraph.

**Figure caption.** State the comparison, the measured quantity and denominator, the
experimental unit and n when available, what each panel shows, and the main
takeaway. Explain an encoding or panel letter only where it is needed to read the
figure. Put the interpretation limit in the caption when it applies to that figure.
Distinguish biological replicates from cells or technical observations; mark missing
information rather than guessing.

**Table caption.** State what the rows and columns are, the unit, the n, and the
statistic or aggregation. A table caption sits immediately above the table.

**Both fail when** the caption repeats the surrounding discussion, carries a claim
stronger than the display, or omits the unit that gives the numbers meaning.

## Reporting checklist

| Check | Pass condition |
| --- | --- |
| Question | The title and Summary name the question or finding, not a workflow |
| Claims | Every Results heading states a finding |
| Evidence | Every main claim cites a figure or table, and every display is cited |
| Units | Every number carries its unit, denominator or group size |
| Uncertainty | Effect sizes have intervals or an explicit statement of what is unavailable |
| Replication | Biological n is distinguished from cells and technical observations |
| Negative results | Null and disagreeing results that bear on the argument are present |
| Methods mapping | Every Results subsection maps to a Methods subsection |
| Numbers | Every value matches a retained table or run record |
| Limitations | Each limit changes how a result is read and is stated once |

## Claim-evidence row

Keep one working row per main claim. It is a reasoning aid, not a report section.

`claim | evidence locator | unit and n | supported conclusion | limit`

A claim with no evidence locator is not ready for Results. A claim whose supported
conclusion is narrower than the draft sentence is rewritten, not defended.
