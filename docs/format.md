# Source manifest and HTML contract v1

A UTF-8 JSON object with schema_version=1 and a nonempty ordered blocks array. Every block has a unique nonempty string id and a kind.

- heading: text and integer level 1–6; HTML h1–h6.
- text: text; HTML p.
- math: text containing the trusted spoken verbalization; HTML element with role="math" and aria-label exactly matching that text. This is not symbolic algebra.
- chart: caption, label_header, value_header (including units), rows as arrays of [label, decimal-string], labels unique. HTML table with caption, two column headers scoped col, and data rows with a scoped row header and a td. Decimal values can differ in formatting but not magnitude.

Annotate each corresponding element with data-ap-id equal to its source ID. Do not nest annotated elements. Preserve native DOM order. Text comparison normalizes NFC and whitespace; it does not normalize case, punctuation, or signs. Every report requires further manual review irrespective of pass status.

The source manifest is trusted input: it must be prepared independently and reviewed. If a transformation agent generates its own expected facts, it can defeat the check. The output is untrusted input and must not be opened in a privileged browser. This verifier parses without executing HTML.

A manifest with source_status=draft is rejected by the verifier. This protects against directly treating the optional PDF adapter output as trusted ground truth. The author/reviewer must correct the extraction and explicitly set source_status to reviewed. This marker is an attestation, not proof of independent validation.
