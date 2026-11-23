---
name: wayfinder
description: Map a research effort too large for one session as a shared decision map in a project wayfinder.md, then resolve one decision ticket per session until the route is clear. Tracks the destination, the frontier of unblocked decisions, the fog that cannot yet be phrased, and what is out of scope; research tickets are delegated, and methodological tickets are always answered by Ethan. Use when an effort spans several sessions or sub-questions, or when the next step is unclear because a decision is outstanding; a single settled question belongs to to-analysis-plan, and its execution and reporting are separate workflows.
license: MIT
---

# Wayfinder

A loose idea has arrived, too big for one session, wrapped in fog: the way from
here to the destination is not visible. Wayfinding is finding that way, not
charging at the destination. This skill charts the way as a shared map, then
resolves its **decision tickets** one at a time until nothing is left to decide.

The destination varies, and naming it is the first act of charting: a plan to
hand to **to-analysis-plan**, a method to lock, or a change made in place. Every
session orients to it before choosing a ticket.

## Plan, don't do

Wayfinding is planning. Each ticket resolves a decision, and the map is done when
the way is clear and nothing is left to settle before someone executes. The pull
to just run the thing is the signal that the map has reached its edge and it is
time to hand over. An effort can carry execution into the map in its Notes, but
absent that, produce decisions.

Completion: each ticket states a decision, not a deliverable.

## The map

The map is one file and the canonical artifact. It lists the destination, the
decisions already made and the open tickets; it is an **index**, not a store. A
decision lives in exactly one place, its ticket record, so the map gists it and
links it rather than restating it.

Open tickets live in the map body. A resolved ticket keeps its answer in the
effort's record and shrinks to one line under Decisions so far: a gist and a
link. Refer to a ticket by its name, never by a bare number; a wall of `D4, D5,
D6` is illegible.

A ticket resolves into a decision entry with the next `D` number, and the index
names it by the ticket title. Decisions migrated into the project before the map
keep their existing numbers and sit in the same list, so the index has one
numbering scheme rather than two.

Template: [`assets/wayfinder_map.md`](assets/wayfinder_map.md). The map's
sections are Destination, Notes, Decisions so far, Frontier, Not yet specified
and Out of scope.

Completion: the map file exists, and no decision appears in two places.

## Tickets and their types

A ticket is a question sized to one session. It carries a type, because the type
decides how it is resolved:

| Type | Mode | Resolved by |
| --- | --- | --- |
| research | AFK | a fresh-context subagent calling **research**: documentation, package source, a method paper |
| grilling | HITL | **grill-analysis**, always; the agent never answers Ethan's side |
| prototype | HITL | **pilot-probe**: a subset run or synthetic fixture to react to |
| task | HITL or AFK | manual work that must happen before a decision: access, metadata, moving data |

A ticket is **unblocked** when every ticket blocking it is resolved. The
**frontier** is the open, unblocked tickets: the edge of the known. Blocking is
written as `Blocked by:` on the ticket, using the tickets' names.

Completion: every ticket has a type, a question and its blocking edges.

## Fog of war

The map is deliberately incomplete. Beyond the live tickets lies the fog: the
decisions that are visibly coming but cannot yet be phrased, because they hang on
questions still open. Resolving a ticket clears the fog ahead of it, graduating
whatever is now specifiable into fresh tickets.

The test is whether the question can be stated precisely now, not whether it can
be answered now.

- Ticket when the question is already sharp, even if blocked.
- Not yet specified when it cannot yet be phrased that sharply.

Do not pre-slice the fog into ticket-sized pieces. One patch may graduate into
several tickets, or none.

Completion: each fog patch is a phrase, not a question, and none duplicates a
live ticket or a settled decision.

## Out of scope

Fog gathers only toward the destination, so work beyond it is out of scope. It
gets its own section: work consciously ruled out of this effort. Scope, not
sharpness, puts it there. A ticket found to sit past the destination is closed
and recorded in one line with the reason, not resolved on the route.

Out-of-scope work never graduates. It returns only if the destination is redrawn,
and then as a fresh effort.

Completion: each out-of-scope line names what was excluded and why.

## Where the map lives

- **One project, several questions**: `wayfinder.md` at the project root. The
  resolved decision is appended to that question's `logs/decisions.md`, and the
  map links it.
- **Cross-project effort**: `SCRNAseq/analysis/wayfinder/<effort>/map.md`, with
  the resolved decisions appended to `decisions.md` beside the map, in the same
  entry format.

The map is not a second report. It never carries results, figures or a narrative.

Completion: the map's location matches the effort's scope, and its decision
records resolve.

## Chart the map

1. **Name the destination** by calling **grill-analysis** on it. The destination
   fixes the scope, so it is settled first.
2. **Map the frontier** by grilling breadth-first: fan across the space rather
   than deep on one thread, surfacing open decisions and the steps takeable now.
   If this surfaces no fog, the way is already clear; stop and say so, because
   the effort needs a plan, not a map.
3. **Create the map** with Destination and Notes filled, Decisions so far empty,
   and the fog sketched under Not yet specified.
4. **Create the tickets that can be specified now**, then wire the blocking edges in a
   second pass, once every ticket has a name to point at.
5. **Fire the research tickets**: one fresh-context subagent each, saving its note
   where **research** says, and linking it from the ticket.
6. Stop. Charting is one session's work and resolves nothing.

Completion: the map exists, the frontier is populated, the fog is written, and
no ticket was resolved.

## Work through the map

1. Load the map only, not every ticket body.
2. Choose the ticket: the one Ethan named, otherwise the first frontier ticket.
3. Resolve it by its type. Fetch a related ticket's detail only when the
   question needs it. If the type is ambiguous, it is a grilling ticket.
4. Record the resolution in the decision record, close the ticket, and append its
   gist to Decisions so far.
5. Graduate whatever fog the answer made specifiable, and remove it from Not yet
   specified. Where the answer invalidates another ticket, update or close it.

**Never resolve more than one ticket per session**, except research tickets,
which run in parallel and settle facts rather than decisions.

Completion: one ticket is resolved and recorded, and the map's index reflects it.

## Handover

When no ticket remains and the fog is empty, the way is clear:

- one question → **to-analysis-plan**;
- an execution the map carried → **implement-plan**;
- a claim the effort produced → **scientific-report-writing**.

Completion: the destination is reached by naming the skill that executes it.

## What this skill does not do

It does not execute a stage, choose a method, or keep a second copy of a
decision. It does not map an effort that fits in one session. Development checks
are in [the validation record](references/validation.md).
