# Package checker schema coverage

`tools/check_package.py` reads `schemas/source.schema.json` and `schemas/record.schema.json`. It enforces the repository's supported schema subset: object closure (`additionalProperties: false`), required fields, scalar/array/object/null types, nonempty strings where specified, enumerations, regex IDs, minimum array sizes, ISO dates, HTTP(S) source URLs, unique IDs, source reference integrity, and the `Observed-working` validation-run requirement. It also checks the top-level source inventory required fields and manifest target map.

The checker does not claim full JSON Schema 2020-12 conformance and has no third-party validator dependency. Schema keywords not explicitly implemented by the checker must not be added without extending and testing the checker. The formal record schema includes `validation_run` so reproducibility evidence remains allowed while observed-working claims require it.
