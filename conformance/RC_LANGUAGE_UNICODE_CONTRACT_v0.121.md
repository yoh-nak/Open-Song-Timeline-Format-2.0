# OSTF 2.0 RC1 language and Unicode boundary contract — Draft v0.121

**Status: RC candidate, not approved.** This document refines verification of existing wire fields without adding fields or editing-engine features.

## Language field (vocalUnits[].language)

- A reader must distinguish **well-formed under the OSTF-defined accepted subset** from fully valid BCP 47. The current schema grammar is a restricted subset, and **must not be described as complete BCP 47 conformance**.
- Language tags consist only of ASCII characters and are limited to 128 characters; the exact accepted grammar is the regex in the released JSON Schema. `und` and `mul` are accepted.
- Writers must preserve case as stored; language tag comparisons should be ASCII case-insensitive. No implicit registry normalization or replacement.
- Valid BCP 47 grandfathered/extended forms outside the subset may be rejected by this release; a future extension requires versioned changes to validators and schema.

## Text ranges and Unicode

- `startOffset` and `endOffset` identify zero-based, half-open **Unicode scalar-value** offsets in the *original stored* `lyrics.documents[].text`. No normalization while reading or saving.
- Edit-safe boundaries must coincide with **extended grapheme cluster** boundaries (Unicode UAX #29). In particular, combining sequences, joined emoji, and flags must not be split. A UTF-16 offset is not a valid substitute for a scalar-value offset.
- A writer must reject unpaired UTF-16 surrogates and produce valid UTF-8 JSON. Text direction (RTL) does not alter logical offset order.
- Syllable/mora splitting is *separate* from grapheme segmentation; don't infer vocal timing from text offsets.
- Implementations must document the Unicode segmentation-version behavior in testing; the Python reference uses the installed `regex` module and the Node verification uses `Intl.Segmenter`. A difference across Unicode versions must be reported, not silently normalized.

## Conformance scope and RC blocking conditions

The vectors in `conformance/v121_language_unicode/vectors.json` test the existing subset and UTF-16/code-point/grapheme boundaries. They do *not* demonstrate total validator parity, nor public OSTF 1.2/1.3 migration correctness. RC1 remains unapproved until the compatibility and release gates are reviewed. Unknown extension preservation remains a separate Writer conformance obligation.
