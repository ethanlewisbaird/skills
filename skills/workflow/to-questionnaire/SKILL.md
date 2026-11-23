---
name: to-questionnaire
description: Turn a decision the analysis cannot answer from its own data into a questionnaire for the person who holds the missing knowledge, such as the experimentalist, the sequencing facility or the genotype source. Interviews only the sending, then writes a discovery questionnaire with answer stubs and a location in the project record. Use when sample provenance, replicate structure, genotype, treatment, capture handling or a protocol detail is unknown and a decision waits on it; reading the data, choosing the method and writing the report are separate workflows.
license: MIT
---

# Ask the person who knows

Some facts are not in the objects, the run records or the package source. They are
held by whoever made the samples, ran the capture or bred the line. This skill turns
the gap into a questionnaire that person can answer in one pass, and records where
the answer will land.

## Interview only the send

The subject is not the interviewer's to grill. Two things decide the document, and
both are answerable now:

1. **Who holds it?** Their role, what they control, and how much context they need.
   An experimentalist who made the libraries needs less framing than a facility
   contact answering one question about a run.
2. **What must come back?** The specific facts that would unblock a named decision
   row: replicate structure, pool composition, treatment timing, capture chemistry,
   genotype assignment, whether a sample was re-used.

Completion: the recipient and the required facts are both written down, and each
fact is tied to the decision row it unblocks.

## Look in the data first

Do not ask for anything the project already records. Search the object metadata,
the sample sheet, the run records, the README and the earlier labbook entries for
each required fact before drafting a question about it.

A question whose answer is in the metadata signals that the record is not
discoverable, which is a different finding: fix the pointer, not the relationship.

Completion: each required fact is marked found or genuinely missing, with where it
was searched.

## Write the questionnaire

Copy [`assets/questionnaire_template.md`](assets/questionnaire_template.md). Order
the questions most-important-first, because an async send may get one pass. Group
them under themes once there are more than a handful.

Rules for the questions:

- one idea per question, never compound;
- an answer stub directly beneath, so a blank is visible;
- a one-line "why this matters" only where the question could be misread or invite
  a throwaway answer;
- "I don't know" and partial answers are explicitly allowed, and asked for;
- no question that asks the recipient to make the analysis decision. They supply
  the fact; Ethan decides what it means.

Completion: every required fact from the first step has a question, and no question
asks for a method choice.

## Record it

Write to `logs/questionnaire_<slug>.md` in the question directory and report the
path. Link it from the blocked decision row in `logs/plan.md` or the wayfinder
ticket, so the wait is visible and the answer has a home.

When the reply arrives, record the answer in the decision row and delete the
questionnaire from the active set. A returned questionnaire is a source, so cite it
the way **research** cites a note.

Completion: the file exists, the decision row links it, and the answer's destination
is named.

## Hand over

The answer returns to **grill-analysis** for the decision, or to
**to-analysis-plan** when the plan is already open.

Completion: the next skill is named.

## What this skill does not do

It does not decide what the answer means, run the analysis, or substitute an
assumption for a missing fact. Development checks are in
[the validation record](references/validation.md).
