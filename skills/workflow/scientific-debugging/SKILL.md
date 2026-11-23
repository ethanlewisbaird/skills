---
name: scientific-debugging
description: Diagnose a wrong result, a silent numerical error or a pipeline failure by building a tight, red-capable check before forming a hypothesis. Establishes a reproducible signal, minimises it, ranks falsifiable hypotheses, changes one variable at a time, then fixes at a real seam and leaves a regression check. Use when counts, cluster membership, DE sign, marker detection or composition disagree with expectation, or a stage fails silently; QC, clustering and DE design are separate workflows.
license: MIT
---

# Scientific debugging

Most analysis bugs throw nothing. Counts are off by a factor, a contrast is
inverted, a cluster absorbs its neighbour, and the pipeline reports success. This
skill builds a signal that fails on the specific wrongness before any theory is
formed, then narrows to a cause. Skipping a phase is allowed only when stated.

## Phase 1: Build a red-capable check

The check is the skill. A tight pass/fail signal that goes red on this defect will
find the cause; bisection, instrumentation and hypothesis tests only consume it.

Ways to build one, roughly in order:

1. **Known-positive control.** A gene, marker or population that must appear at a
   stated level. Its absence is red.
2. **Invariant.** Cell-ID set equality, count totals, library size, gene totals,
   metadata cross-tabulation. A broken join is red.
3. **Replay one stage** from a saved input and diff against the accepted output.
4. **Differential loop.** Run old and new versions on the same input and diff.
5. **Planted defect.** Inject a known error into a synthetic fixture; the check
   must catch it. A check that passes the planted defect is not a check.
6. **Bisection.** Over commits, checkpoints or parameter values, bisect to the
   state where the symptom appears.
7. **Subset harness.** The smallest cell or sample subset that still shows the
   defect, run unattended.

Treat the check as a product: make it seconds not minutes, deterministic (fixed
seed, no network, a pinned subset), and sharp (assert the symptom, not "ran
without error").

Completion: one command has been run at least once, goes red on this defect, and
its invocation is shown. No red-capable check, no Phase 2.

## Phase 2: Reproduce and minimise

Run the check and confirm it fails for the reason described, not a nearby one.
Capture the exact symptom: the count, the sign, the cluster, the missing marker.

Then shrink the repro one element at a time, re-running after each cut, keeping
only what is load-bearing. Stop when removing any remaining element turns the
check green. A minimal repro halves the hypothesis space and becomes the
regression check.

Completion: the check is red for the stated symptom, and every remaining element
is load-bearing.

## Phase 3: Hypothesise

Write three to five ranked hypotheses before testing any. Each must be
falsifiable and name its prediction:

> If <cause>, then <change> removes the symptom, and <other change> worsens it.

Show the ranked list to Ethan before testing; domain knowledge often re-ranks it
immediately. Do not block on the answer when Ethan is away, but do not skip the
list.

Completion: the ranked list exists, each hypothesis carries a prediction, and it
has been shown.

## Phase 4: Instrument one variable at a time

Each probe must test a specific prediction. Prefer inspection of the live session
(a breakpoint or an object print) over logging, and targeted logging at the
boundary that distinguishes two hypotheses over "log everything".

Tag every debug line with a unique prefix such as `[DEBUG-a4f2]`, so cleanup is one
grep. Change one thing per run; two changes prove nothing.

For a performance regression, measure a baseline first, then bisect. Logs are the
wrong instrument for time.

Completion: each probe maps to a hypothesis and one variable changed per run.

## Phase 5: Fix at a real seam

A correct seam exercises the defect pattern as it occurs at the call site: the same
join, the same aggregation, the same contrast. A unit check that cannot reproduce
the chain gives false confidence.

Before the fix, turn the minimised repro into a failing regression check at that
seam, watch it fail, apply the fix, and watch it pass. Re-run the original check
against the un-minimised case. When no correct seam exists, that is itself the
finding: record it, because the architecture is what prevents the defect being
locked down.

Completion: the original check is green, and the regression check is in place or
its absence is recorded with the reason.

## Phase 6: Clean up

- the original repro no longer reproduces;
- `[DEBUG-` returns nothing;
- throwaway probes are deleted, or moved to a clearly named scratch location;
- the cause is stated in the commit message, so the next reader learns it;
- a fix that changes a method value returns to **grill-analysis**, because the
  corrected value is a decision, not a repair.

Completion: the four checks are run, and the commit states the cause.

## What this skill does not do

It does not choose a method, re-run an analysis to make a result appear, or write
the report. A defect that turns out to be a design problem is a decision for Ethan,
not a patch. Development checks are in
[the validation record](references/validation.md).
