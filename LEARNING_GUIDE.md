# Interview learning guide

## 1. Understand the problem
A hallucination is often an unsupported or incorrect model statement. Lack of evidence is not proof of falsehood. This project checks whether structured claims are supported by the evidence they cite. It deliberately does not assess truth beyond the provided records.

## 2. Follow the code
1. `build_dataset.generate()` creates 12 fictional records and six controlled perturbations per record.
2. `validate_fact()` enforces the structured schema and finite numerical values.
3. `key()` normalizes entity and attribute names but preserves unit case.
4. `audit()` indexes evidence by source ID and iterates over unique cited IDs. Unknown IDs are flagged. Matching entity, attribute and unit identify relevant facts; numeric equality distinguishes agreement from disagreement.
5. The presence of both agreement and disagreement produces `conflicting`. Neither produces `insufficient`.
6. Citation status is computed independently, so a valid supporting citation does not excuse a nonexistent additional citation.
7. `evaluate()` compares the predicted labels to expected labels, calculates separate accuracies and populates a confusion matrix.
8. The CLI loads JSON from disk and writes a reproducible report. No network calls are made.

## 3. Work through an example
Use S01 (fictional Sample Alpha, boiling point 100 °C). Claim 100 °C with S01: supported. Claim 101 °C with S01: contradicted. Claim 100 °C with no citation: insufficient, missing. Claim 100 °C with S01 and UNKNOWN: supported, mixed. Add a source asserting 99 °C and cite it alongside S01: conflicting, mixed.

## 4. Interview questions
- **Why separate claim and citation labels?** A claim may have evidence while also citing an invented source. Conversely, an existing source may be irrelevant or contradict the claim.
- **Is insufficient evidence a hallucination?** Not necessarily. It means the cited evidence does not establish the claim. A falsehood requires stronger evidence of contradiction.
- **How do you classify contradictions?** In this restricted schema, entity, attribute and unit must match while values differ. This is not semantic contradiction detection in arbitrary language.
- **What does 100% benchmark accuracy mean?** All synthetic expected labels match the implemented rules. It is not a real-world model performance estimate.
- **What is a confusion matrix?** A table counting expected versus predicted classes. It exposes which labels the system confuses. The conflicting class has no examples in the main benchmark, so its benchmark recall cannot be measured.
- **Why is source reliability important?** A citation can exist and support a claim while being unreliable. This project assumes supplied structured facts; source credibility needs a separate layer.
- **How would you expand this into a real LLM evaluation?** Collect public, dated evidence snapshots, independently annotate atomic claims and evidence passages, create a private holdout set, add retrieval and claim extraction, and evaluate semantic entailment with calibrated human review. Report precision, recall and abstention separately.
- **How is the code tested?** Unit tests cover each label, citation failure modes, conflicting evidence and reproducibility. CLI integration verifies generated reports. CI is configured for Windows and Ubuntu.

## 5. Personal contribution exercises
1. Run the tests and explain every failure label without reading this guide.
2. Add ten independently authored claims and evidence records, including contradictory records and ambiguous units.
3. Write tests before adding unit conversions; ensure case-sensitive unit matching remains correct.
4. Add per-class precision and recall with explicit zero-support handling.
5. Build a dated evidence corpus from reputable public sources, recording actual URLs and quotations within permitted limits. Manually verify the extracted facts and do not claim URL validity from source-ID checks.
6. Ask a second reviewer to label claims independently and measure agreement; reserve a holdout set.
7. Document your changes and measured results, distinguishing synthetic cases from actual LLM outputs.
