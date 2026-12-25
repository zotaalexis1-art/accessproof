# Evaluation protocol

## Current stage

The deterministic corpus contains 10 independently parameterized synthetic source documents, each with one clean variant and 11 single-fault variants. The generator supplies expected pass/fail labels before the verifier runs. The cases are selected to exercise known rules; the benchmark does not estimate production accuracy. Reproduce with python -m accessproof benchmark.

## Proposed next stage

1. Recruit accessibility practitioners, educators and document conversion maintainers. Obtain permission and document source licenses.
2. Independently annotate source manifests (two reviewers for a subset; adjudicate disagreements). Freeze a held-out corpus before adapter implementation.
3. Test real PDF/HTML transformations, report per-type precision/recall, document-level false negatives and error severity. Include clean transformations with legitimate semantic rephrasing.
4. Compare with structural accessibility validators and manual checking; do not imply that complementary tools are competing on the same task without comparable protocols.
5. Run assistive-technology sessions with consent and compensate participants if funding permits. Do not collect unnecessary personal data.
6. Publish failures and limitations, dataset hashes/licenses and reproduction commands.

No external participants, institutional affiliations, funding, formal adoption or independent results are claimed as of v0.1.0.

## Execute a frozen labeled corpus

Create a JSON manifest within the corpus root with schema_version=1, dataset, label_scope and cases. Each case specifies unique id, relative source JSON and output HTML paths, expected_pass (boolean independently assigned before scoring), category, provenance, license and label_method. Keep the source manifest and labels inaccessible to the transformation model beyond whatever source content is essential for its task. The scorer does not execute output HTML or contact model providers. Record model ID, prompt version, parameters and token counts separately in the experiment log.

Run python -m accessproof evaluate path/to/manifest.json --output path/to/results.json. A positive prediction means a fidelity violation, so precision/recall refer to detecting violations. Undefined ratios are null. Outputs include hashes to support replication. Do not share copyrighted or private material without permission. The included examples/evaluation.json is only a synthetic smoke test.
