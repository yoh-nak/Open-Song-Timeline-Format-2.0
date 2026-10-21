# OSTF 2.0 — Semantic Conformance Rules (RC candidate v0.112)

**Status:** Draft candidate, not ratified. This document defines required outcomes for validators, not a mandatory editing API. No new normative JSON fields are introduced.

## Validation model
A conforming document MUST pass (1) JSON parsing, (2) bundled JSON Schema, and (3) semantic validation. A valid schema alone is insufficient. Validators MUST reject violations marked ERROR below. A warning MUST NOT by itself invalidate a document. Readers MUST NOT silently repair data when validating.

## Rules

| ID | Level | Scope | Rule |
|---|---|---|---|
| SEM-001 | ERROR | Global IDs | IDs for sections, chords, melody tracks, notes, clips, lyric documents, phrases, units, vocal units and alignments MUST be unique according to the agreed identifier namespace. RC blocker: reconcile implementation-specific namespace differences before freezing. |
| SEM-002 | ERROR | Refs | `documentId`, `phraseId`, `unitId` and `noteIds` MUST refer to existing eligible objects. Invalid or cross-track note references MUST be rejected. |
| SEM-003 | ERROR | Chord intervals | `start >= 0`, `duration > 0` and events in harmony MUST NOT overlap. Adjacent events are permitted. |
| SEM-004 | ERROR | Melody | Notes in a monophonic track MUST NOT overlap. A note can cross chord, bar and section boundaries. |
| SEM-005 | ERROR | Melody clips | Clip `noteIds` MUST exist on the parent track, belong to no other clip of that track, contain no duplicate IDs, and lie within clip interval. Clip ranges on one track MUST NOT overlap. Clips are optional; notes without clips are valid. |
| SEM-006 | ERROR | Text spans | Each phrase span MUST be within its canonical document; `startOffset <= endOffset`; unit spans MUST be contained within their phrase and MUST match the document slice as defined by the current model. Offsets are Unicode code-point indices, not bytes or UTF-16 code units. |
| SEM-007 | ERROR | Alignment | A lyric unit MAY map to multiple notes (melisma); mapped IDs MUST exist, be unique, and follow chronological order. Incompatible multiple assignment MUST be rejected; a lyric may remain unaligned. |
| SEM-008 | ERROR | Vocal syllables | Vocal syllable indices/segmentation and reconstructed vocal text MUST satisfy the current vocal data model. Exact corner cases remain governed by the matching conformance vectors until RC freeze. |
| SEM-009 | ERROR | No Chord | `symbol == "N.C."` MUST NOT have a populated `noteProfile`; an absent/empty profile is valid. `symbol == ""` denotes unresolved harmony and MUST NOT be treated as `N.C.`. |
| SEM-010 | ERROR | Clock | Tick values MUST use PPQ 960, meter change events MUST fall on complete bar boundaries and tempo/meter events MUST maintain valid event ordering and positive BPM. |
| SEM-011 | WARNING | Harmony meaning | A musical disagreement between a normal chord symbol and its optional note profile SHOULD be reported for review, not automatically corrected. A validator MUST NOT silently rewrite either field. |
| SEM-012 | WARNING | Legacy display hints | A broken legacy chord display hint MAY be reported for review without changing canonical lyrics or independently timed lyric phrases. This rule does not excuse dangling *normative* references. |

## Identifier namespace decision required
The historical specification says IDs are globally unique. Before RC1, the reference validators must be audited for whether they apply *global* uniqueness or per-collection uniqueness, including optional vocal units and clips. A mismatch is a **blocking issue**, not grounds to weaken the requirement without a versioned decision.

## Undefined or deliberately excluded
- Complex editing operations (split/merge/section swap) are not part of format conformance.
- MIDI velocity, CC, pitchbend, plugin and performance state are not core format properties.
- Exact end-user text-edit handling at grapheme boundaries is an editor rule; serialized offsets remain Unicode code-point offsets.
- Authentic v1.2/v1.3 migration remains unverified; conversion acceptance is separate from 2.0 file conformance.
- A `N.C.` event is distinct from absent harmony and from an unresolved chord (`""`).

## RC gate
The release gate MUST run schema and semantic checks against the same corpus, compare Python and Node verdicts, and publish any disagreement. Do not label this spec RC1 until namespacing, semantic parity, authentic migration examples, and schema version literal are reviewed.
