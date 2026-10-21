# OSTF 2.0 — Legacy 1.2/1.3 migration contract (Draft v0.117)

**Status: RC candidate; NOT proof of compatibility with published 1.2/1.3 originals.**

OSTF 2.0 is a music composition exchange format. This document specifies preservation and diagnostics, not editing-engine implementation.

| Rule | Data | Required treatment |
|---|---|---|
| `LEG-001` | section_order | Section ordering, names and IDs where present must survive; created IDs must be explicitly recorded. |
| `LEG-002` | meter | Bar/section meter numerators, denominators and effective positions must survive; do not silently replace invalid meters with 4/4. |
| `LEG-003` | tempo | Tempo changes and effective relative positions must be retained; unknown timing unit requires an error rather than guessing. |
| `LEG-004` | chord_symbol | Preserve chord symbol as authored, including enharmonic spelling, slash bass, extensions, and original string. |
| `LEG-005` | chord_timing | Preserve start and length through documented timebase conversion; reject ambiguous tick or bar units. |
| `LEG-006` | note_profile | Map valid MIDI pitches 0..127 to noteProfile; preserve all other original values in an opaque extension with diagnostic. |
| `LEG-007` | lyrics_text | Preserve exact lyric text, line breaks and Unicode codepoints; no normalization or translation. |
| `LEG-008` | lyric_display_anchor | Keep original chord-linked display anchors as legacy hints; no automatic precise vocal-unit timings. |
| `LEG-009` | unknown_fields | Retain unknown options and distinct values null, false, 0, empty object, empty array as separate values. |
| `LEG-010` | source_integrity | Do not change source bytes; record cryptographic hash and warnings in sidecar report. |
| `LEG-011` | version_claim | Synthetic fixtures never qualify as provenance-verified released v1.2/v1.3 originals. |
| `LEG-012` | validation | A migrated file must pass schema and semantic checks; if loss is detected report non-conforming and do not declare lossless. |

## Release gates

1. Supply real released v1.2 and v1.3 originals, recording source/provenance and SHA-256. Do not relabel synthetic fixtures as originals.
2. Compare each original against conversion at field level, including chord event count/timing, Note Profile, meter, lyrics and display anchors.
3. Validate converted output with OSTF 2.0 Schema and semantic validators; report discrepancies without inventing vocal alignment.
4. State any known lossy mappings explicitly; conversion warnings cannot be silently promoted to a pass.
5. Confirm unknown metadata round-trips. Preserve original files untouched.

## Gate scope

Format compatibility can be released with an honest, bounded migration support statement. Broad **lossless legacy compatibility** cannot be claimed until representative originals are independently verified.

For RC1, keep 1.x migration a separately reported compatibility gate, rather than freezing new editing engine APIs.
