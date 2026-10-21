# OSTF 2.0.0 — Core Specification

**STATUS: OSTF 2.0.0 publication baseline.** This specification and accompanying schema are the publication baseline. Any contradiction between prose, schema, and semantic rules is a tracked erratum, not permission to silently reinterpret content.

## 1. Scope and conformance
OSTF is a UTF-8 JSON composition-interchange document, normally named `.ostf`. It preserves song structure, chord symbols and optional voicings, melody pitches and note intervals, and lyrics with optional pronunciation/alignment. It is not a MIDI performance, audio, instrument, effects, mix, or DAW-session format. **No specific editor operation, UI, audio/MIDI playback engine, or Python/Node.js implementation is required to implement OSTF.**

Reader: recognize versions supported, parse the JSON, validate the schema plus semantic constraints, and refrain from inventing missing composition data. Writer: produce conforming files, preserve unedited data and opaque extensions for full-document saves, or refuse unsupported lossless saves. Converter: describe conversions and losses, without inventing lyric timing or melody notes. Claims about full OSTF 1.2/1.3 compatibility require real-file evidence.

## 2. Envelope and version
The eight required root fields are `format`, `version`, `ppq`, `song`, `timeline`, `harmony`, `melodies`, `lyrics`. Required root containers can be empty of musical content. Final wire identity: `format="OSTF"`, `version="2.0.0"`, `ppq=960`. Earlier `2.0.0-draft.1` and `2.0.0-rc.1` identifiers are prerelease variants, not valid final version markers.

## 3. Time and structure
Positions are integer ticks from zero at 960 ticks per quarter note. Intervals are half-open `[start, start+duration)`; durations for events are positive. `timeline` contains `sections`, `meterChanges`, `tempoChanges`. Tempo is quarter-note BPM. The initial meter/tempo event occurs at tick 0. Meter boundaries must follow valid bar math; bar numbers are calculated from timing/meter, not an independently mutable source of truth. Sections may have gaps. Normal chord edits MUST NOT silently move melody or lyrics. Structural time edits require an explicit policy and must maintain reference integrity.

## 4. Harmony
`harmony` may be empty; each chord event has `id`, `start`, `duration`, `symbol` and optional `noteProfile` (MIDI note numbers 0..127). Chords must not overlap. `symbol=""` means unresolved chord; `symbol="N.C."` is explicit no chord. An N.C. event MUST NOT have a non-empty `noteProfile`. The original chord spelling, slash bass and tensions remain textually authoritative. Unknown chord-specific settings may be preserved opaquely but not automatically interpreted. A harmonic disagreement between symbol and voicing should not silently rewrite the voicing.

## 5. Melody
`melodies` may be empty. Each monophonic line stores stable note IDs, pitches (0..127), integer positions/durations, and optionally Melody Clips grouping **existing** note IDs. Melody Clips never duplicate or own notes. A note belongs to at most one clip in its line; its interval must fit the clip. Notes may cross bar/section boundaries but notes within the same monophonic line must not overlap. Rests are gaps.

## 6. Lyrics and vocal alignment
`lyrics` has required arrays `documents`, `phrases`, `units`, `alignments`, which may be empty. `documents[].text` is the canonical display text, and optional `vocalText` represents singing/reading text. Phrase and unit character offsets use **Unicode code point offsets**, are half-open, and MUST resolve within their source document and at grapheme-safe editing boundaries. A lyric unit can align to one or more ordered note IDs for melisma. Unaligned lyrics and unlyricized melody are legal. Language tags must follow the agreed supported BCP-47 subset; do not claim full registry validation. Legacy chord-based lyric display anchors are hints, not canonical lyric timing.

## 7. References and extensions
All IDs of core identifiable objects MUST be unique across the document, not only within their object types. Type-specific references MUST resolve to the correct kind (e.g., documentId to lyric document, noteIds to melody notes). Semantic validation is required in addition to JSON Schema. Readers ignore unknown extensions safely; full-document writers preserve unedited opaque content or explicitly refuse to save if preservation is impossible. Exporting a subset is an explicit potentially lossy operation and must not be mistaken for Save.

## 8. Migration and release limits
1.x->2.0 conversion should preserve timeline, chord symbols, Note Profile, canonical lyrics and display hints whenever representable. When exact singing timing was absent from 1.x, do not fabricate it. Report missing/uninterpreted information and never silently overwrite the source file. The bundled converter is best-effort; complete compatibility with released 1.2/1.3 originals has NOT been proven.

## 9. Normative and informative materials
The normative publication baseline consists of this specification, `schema/ostf-2.0.schema.json`, and its semantic constraints described here. The `conformance/` documents clarify test expectations, but historical RC labels in filenames are archival and not additional release gates. Validators, Max integration, playback logic, editing algorithms and legacy conversion code are reference implementations and are not mandated.

## 10. Release compatibility and errata
OSTF 2.0.0 is a published-format baseline, not a claim that every existing tool is conformant. Authentic published OSTF 1.2/1.3 files have not been independently validated for complete migration, nor have individual Max for Live tools been certified. These are documented limitations, not withheld requirements of the composition interchange format. Technical clarifications that preserve compatibility may be released as 2.0.x; format extensions that alter compatibility require a new version.
