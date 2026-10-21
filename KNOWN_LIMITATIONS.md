# OSTF 2.0.0 — Known limitations and compatibility statement

- Existing OSTF 1.2/1.3 published originals have not yet undergone a verified full migration corpus test. Complete backward compatibility is **not claimed**. Legacy conversion is a separate, optional workflow with explicit loss/warning reports.
- The OSTF 2.0.0 specification does not prescribe GUI operations, DAW synchronization, playback, or a Python/Node.js engine.
- The included JSON Schema validates syntax and structure, not the entire semantic contract (IDs, references, phrase alignment, timelines). Implementers must additionally check semantic constraints.
- No actual Max for Live Chord Arranger/Player/Writer file roundtrip is certified by this package. Such testing is product certification, not a prerequisite for publication of the data-format standard.
- Publishing 2.0.0 does not prohibit later 2.0.x corrections or a backward-incompatible 2.1 evolution; changes must be versioned explicitly. Do not silently modify the meaning of an already published 2.0.0 field.
- The GitHub URL in the JSON Schema is an identifier. Publication/upload to GitHub has not been performed by this process.
