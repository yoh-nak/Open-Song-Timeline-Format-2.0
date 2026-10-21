# OSTF 2.0 — Reader/Writer Preservation Contract (v0.122)

**DRAFT: proposed RC1 normative language. Not an approved 2.0 release.**

## Conformance roles

- **Reader**: determine whether `format`, `version`, `ppq` and required containers can be understood; validate supported schema and normative semantic constraints before claiming full conformance. Unknown extension data is not equivalent to an error merely because it is unrecognized. A reader MUST NOT fabricate absent melody notes, voice timing or chord structure.
- **Writer (full-document)**: when loading a valid document and saving after an edit, MUST preserve every unedited core layer and unknown JSON members, including members nested in objects or `extensions`. If unable to do so, MUST decline the purported lossless Save with a meaningful diagnostic, rather than silently omit data. Save As has the same preservation obligation.
- **Exporter**: may deliberately output a subset of the composition only upon explicit user intent; MUST label the result as a subset/lossy export and MUST NOT replace the original full document by default. An exported OSTF file MUST still satisfy all required containers and references; references to omitted objects must be resolved, dropped with explicit documented loss, or export rejected.
- **Converter**: MUST report unrepresentable information and uncertain mappings; preserving unparsed old options opaquely does not imply the software understands them. No fabricated exact vocal timing in legacy migrations.

## Preservation boundary

1. `harmony`-only updates preserve `song`, `timeline`, `melodies`, `lyrics` and unedited root keys, except changes expressly authorized as structural timeline operations.
2. Unknown namespaced and non-namespaced JSON members MAY be present where the schema permits them. Preservation applies to **all original JSON values**, not only known `extensions` keys. JSON object key order or whitespace need not remain byte-identical; parsed JSON value equality is sufficient, preserving arrays in order, values and Unicode strings.
3. `null`, `false`, `0`, `[]`, `{}` and an absent member MUST remain distinguishable. No lossy truthiness filtering.
4. For unknown members inside an **edited object**, the writer MUST retain those members unless the editor explicitly changes their semantics and reports the modification. When object replacement makes unknown data impossible to retain safely, block Save or require a separate explicitly lossy export.
5. An old-version document MUST NOT be silently upgraded when saved. If conversion is requested, produce a new validated document and report its conversion status.
6. A full-document Save MUST NOT silently erase dangling or unknown references. For core reference failures, report invalidity; legacy display hints can remain preserved with a Needs Review diagnostic according to the legacy-hint policy.

## Three different outcomes

| Action | Unknown/unedited data | Full OSTF container | Diagnostic |
| --- | --- | --- | --- |
| Save | preserve | required | error if lossless Save impossible |
| Save As | preserve | required | error if lossless Save impossible |
| Explicit Export | may deliberately omit | still required for OSTF target | disclose omitted layers/fields and reference resolution |

## Conformance tests

Use the included `conformance/v122_preservation/` cases to verify an intentionally independent, format-only reference transform. These tests show a correct preservation *contract* and are not proof that an actual M4L Writer or the bundled Python edit engine implements it. Each production Writer must demonstrate its own load–edit–save–reload round trip.

## Open release work

Legacy original-file compatibility 1.2/1.3 has not been verified. RC1 format/version freeze, accepted fixtures, complete Python/Node parity, and writer round-trip in the target application remain open. This proposal does not add MIDI performance/CC/velocity to core OSTF.
