# Open Song Timeline Format (OSTF) 2.0.0

This archive contains the OSTF 2.0.0 standard publication baseline, normative schema, examples, and Python/Node.js **native 2.0.0** semantic validators. The normative files and validators are distributed with the dual licensing described in `LICENSE.md`.

- `SPECIFICATION.md`: publication-baseline definition and limitations
- `schema/ostf-2.0.schema.json`: final JSON Schema
- `examples/`: 17 validated `.ostf` example files
- `validators/validate.py`: JSON Schema + Python semantic checks (`pip install jsonschema`)
- `validators/validate.js`: independent Node.js semantic checks (`node`, no npm install)
- `KNOWN_LIMITATIONS.md`: legacy/M4L compatibility disclosures
- `LICENSE.md`: file-by-file license scope; `LICENSE-DOCS-CC-BY-4.0.md`: CC BY 4.0 legal text link; `LICENSE-CODE-MIT.txt`: full MIT terms

Run `python validators/validate.py examples/*.ostf` and `node validators/validate.js examples/*.ostf`. These tools check composition-file validity, not actual device read/write certification.

## Public release

Version: **2.0.0**. Git tag: `v2.0.0` (create upon publishing to GitHub).

The public repository owner must review attribution and then publish this directory as a GitHub repository/release; this archive alone does **not** publish it. See `KNOWN_LIMITATIONS.md` for not-yet-tested legacy and M4L interoperability.

## Complete field manual / sample collection

- **`PARAMETER_REFERENCE_COMPLETE_JA.md`**: Japanese exhaustive catalog of all explicitly declared v2.0.0 Schema field paths and constraints.
- **`FIELD_REFERENCE_ALL.csv`**: machine-readable field inventory.
- **`EXAMPLE_CATALOG_JA.md`**: sample file index.
- **`COVERAGE_REPORT.json`**: per-field appearance coverage.
- **`VALIDATION_RESULTS.json`**: validation results of shipped `.ostf` samples.

The field coverage guarantee refers to *declared JSON Schema fields*, not every possible vendor extension or value combination.
