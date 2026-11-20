---
name: scientific-report-writing
description: Draft or revise a paper-style scientific report from existing analysis results, with a short summary, claim-led Results, reproducible Methods and explicit Limitations maintained as analysis.md. Use when turning an analysis directory into a paper-like account, restructuring a narrative into Results and Methods, or checking that claims, figures, units and methods agree; manuscript submission, literature review and technical run records are separate workflows.
license: MIT
---

# Scientific report writing

Produce a paper-style report from an existing analysis: a short summary, claim-led
Results, reproducible Methods and explicit Limitations, maintained as `analysis.md`.
The report is the scientific account a reader can judge; the README and run records
remain the technical provenance. Writing the report never authorizes a rerun, a
changed parameter or a new claim, and an unresolved analysis question goes back to
Ethan instead of into the prose.

## Establish the report contract

Read the existing report or generator, accepted-result documentation, README, run
records and the tables or figures the report will use. Identify the research
question, the comparisons that answer it, the supported conclusions and the
unresolved issues. Distinguish an editorial request from authorization to rerun an
analysis or alter an accepted parameter.

Use the existing question-level report directory and its generator when one exists.
A child analysis report updates its parent with the purpose, findings, evidence,
decision, implications and limits; a link alone is insufficient. Do not create a
second summary document, handoff note or validation report.

Set the ceiling before drafting. Defaults are 6,000 words and 10 figures or tables
combined for the whole report, counted across narrative, headings, captions and
table text; references are excluded. These are ceilings, not targets, and explicit
user limits take precedence. A paper-like report is governed by its claims, not by a
paragraph quota.

Completion: a written contract naming the question, reader, accepted inputs, report
sections, ceiling, sibling reports and what is editorial versus analytical.

## Write the summary and title

Make the title name the question or the finding at the highest level the evidence
supports. Prefer a concrete scientific noun over a workflow or software name, and
keep it under about 20 words.

Write one summary paragraph of 150–250 words. State the question, the data and
approach in one or two sentences, the one to three findings that carry the answer
with their direction, magnitude and comparison, and what the evidence does not
establish. The summary compresses the argument; it is not a list of every result.

Completion: the summary states the problem, the approach, the main findings with
numbers and comparisons, and the bound, in one paragraph.

## Write Results as claims

Use one subsection per claim and make the heading state the finding, not the
procedure. Order subsections by what each establishes for the next, not by workflow
chronology or figure order.

Each subsection runs four moves: why the comparison is needed; what was compared,
with the analysed unit and n; the observation with direction, magnitude and
uncertainty; and what the observation establishes. A reader who knows the biology
should be able to follow the first and last sentence of every subsection; technical
detail belongs in the middle.

Cite each figure or table where its claim is made and in number order. Report the
comparison, not the panel sequence: a composite figure supports one claim, and its
panels are named only where they carry distinct evidence. Keep results the argument
needs even when they are null, negative or disagree with another metric; state what
each metric captures when they diverge.

Keep observation and interpretation distinct. A bounded interpretive sentence is
allowed where the inference is not obvious; mechanism, literature context and
speculation are not. Do not narrate attempts, implementation checks or what was
verified; those belong in the technical record. Avoid procedural openers such as
"We next investigated" as a repeating pattern.

Completion: every Results subsection names a claim, its evidence, its unit and n,
its uncertainty and what it establishes; every figure and table is cited once in
number order and no citation lacks a display.

## Write Methods for a sceptical reader

Write the Methods so another analyst can judge whether the results are valid and
repeat the analysis. Order the subsections as the work was designed: data and
samples; processing and quality control; statistical analysis; software and
reproducibility. Add a methods subsection only where a distinct procedure needs its
own description.

State the unit of replication and the n for every group, the inclusion and exclusion
rules, and the analysis choices that affect interpretation with their reason. Name
the test, the effect size and interval, the multiplicity family, and the software and
version for each analysis. Define every term and label used in Results. Where a
choice was selected after looking at the data, say so.

Keep commands, input paths, Slurm job IDs and parameter inventories in the README and
run records; cite the record instead of copying it. Do not put results, interpretation
or a defence of a choice in Methods. A sensitivity analysis that supports a claim
belongs with the claim or in the technical record, not in Methods.

Completion: every Results subsection has a corresponding Methods subsection, and
every parameter, unit, test and version checks against the retained record.

## Bound the claims in Limitations

Write one to three paragraphs. State only the limits that change how a result is
read: design limits such as confounding, one biological pool or missing replication;
measurement limits such as an unvalidated classifier or an ambient estimate; and
unresolved analysis questions.

State each limit once, name the claim it bounds and the direction of the uncertainty.
Do not itemize self-criticism, repeat caveats already stated in Results, or end on a
promise. Do not introduce a new result or a new explanation here.

Completion: each material limit names the claim it bounds, and no limit is repeated
from Results.

## Format the Markdown report

Maintain `analysis.md` at the analysis root with one H1 title and the H2 sections
`Summary`, `Results`, `Limitations` and `Methods`, in that order. Keep figures in the
existing `figs/` directory and link them relatively; never embed base64 images or
HTML wrappers.

Place each image on its own line, then a blank line and a caption paragraph beginning
`**Figure N.**`. Number figures sequentially, cite them in Results, and put the
comparison, unit, n and takeaway in the caption. Place a table caption beginning
`**Table N.**` immediately above a GitHub-flavoured pipe table. Use `$...$` for
inline mathematics and `$$...$$` for blocks.

Read the result with the VS Code Markdown preview (`Ctrl+Shift+V`, or `Ctrl+K V`
beside the source); relative images, tables and mathematics render without an
extension. Resolve the format details and the export command in
[references/markdown_report.md](references/markdown_report.md).

Completion: the report renders with its images and tables, every local link resolves,
and no HTML, CSS or data URI remains.

## Check the evidence and finish

Verify every numerical statement against the retained table, script output or run
record; check units, denominators, sample counts and figure/label agreement.
Re-render after a requested removal and confirm it stays absent. Put validation
findings that affect scientific confidence beside the claim they qualify, and keep
routine artifact checks in the technical record.

Run the bundled checker on the maintained file:

```bash
python /path/to/scientific-report-writing/scripts/check_report.py analysis.md --json
```

The checker covers section presence and order, word and display ceilings, figure and
table captions and numbering, figure citations, local targets, placeholders and HTML
leakage. It does not verify scientific claims, image readability or preview layout.
Inspect selected figures and the rendered preview, and record the checker result in
the existing run record rather than a new file. Read
[references/section_contracts.md](references/section_contracts.md) when a section's
contract is unclear.

Completion: the checker passes, the numerical and visual checks are recorded, and
README links point to the accepted report.

## Hard gate: write only what the record supports

Every number, parameter, version, method statement and citation traces to a retained
table, script or run record. A missing fact is marked unresolved and reported to
Ethan; it is never filled from memory, plausibility or another dataset. A report edit
never reruns an analysis, changes an accepted parameter or creates a new result. When
a discrepancy could be either a report error or an analysis problem, stop and present
the evidence; Ethan chooses the remedy.

## Decision request

1. Which claims and figures are accepted for the report, and whether an unresolved
   question is reported as a limit or investigated before the claim is written.
   Investigation pauses the affected subsection.
2. Whether a numerical discrepancy is a report error to correct or an analysis
   problem that needs a new authorized stage.
3. Whether an existing `analysis.html` report is replaced by `analysis.md` now or
   after the next substantive revision.

## Validation

Run the checker's fixture suite when the checker or its conventions change:

```bash
python /path/to/scientific-report-writing/scripts/test_check_report.py
```

The record of fixtures, activation prompts and real-report checks is
[references/validation.md](references/validation.md). A passing suite covers the
mechanical contract only; scientific claims, numerical agreement and preview
layout remain manual checks.

Related skills: figure styling is **single-cell-plot-style**; statistical design and
inference belong to **single-cell-differential-expression**, **scrna-integration** and
the analysis skill that produced the result; technical provenance stays in the
project README and run records.
