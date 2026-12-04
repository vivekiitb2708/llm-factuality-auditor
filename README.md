# LLM Hallucination & Factuality Auditor

[![Python Tests](https://github.com/vivekiitb2708/llm-factuality-auditor/actions/workflows/tests.yml/badge.svg)](https://github.com/vivekiitb2708/llm-factuality-auditor/actions/workflows/tests.yml)

An AI-assisted educational benchmark for auditing structured numerical claims against cited evidence. It separates evidence support from citation integrity and reports correctness and a confusion matrix. No API keys or third-party packages are required.

## Quick start
Python 3.10+:

```sh
python -m unittest discover -s tests -v
python auditor.py --output report.json
```

On Windows use `py -3.12` instead of `python`. Regenerate the synthetic dataset with `python build_dataset.py`. The included GitHub Actions workflow runs tests and explicitly checks benchmark scores on Windows and Ubuntu with Python 3.12.

## Data and scope
`data/sources.json` contains 12 fictional source records across science, finance, operations and technology. Each contains a structured fact and a human-readable rendering. `data/benchmark.json` contains 72 cases (six variations per source): a supported claim, a numeric contradiction, an irrelevant attribute, an unknown citation, a missing citation, and a citation to an unrelated source. All labels are constructed, not independently annotated. These are not real scientific or financial source documents.

Each claim has an entity, attribute, numerical value and unit. Only the cited source records are inspected. The text field is not parsed; structured facts are the authority in this closed-world exercise. Entity and attribute matching is case-insensitive, units are case-sensitive and no unit conversion or approximate numeric comparison is attempted. Input requires finite numeric values, not strings or booleans. A different unit is treated as insufficient evidence rather than a contradiction.

## Labels and citation integrity

| Claim label | Meaning |
|---|---|
| supported | At least one cited fact matches the claim and none contradict it |
| contradicted | At least one cited fact has the same entity, attribute and unit but a different value, with no supporting fact |
| insufficient | No relevant fact exists in the cited records |
| conflicting | Both supporting and contradicting cited facts exist |

Each citation is independently classified as supported, contradicted, irrelevant, unknown, or conflicting. Overall citation status is `missing` for no citations, the common status if all agree, and `mixed` otherwise. A supported claim can still include a fabricated citation; the per-citation results expose that error. Duplicate citation IDs are deduplicated. Duplicate source or benchmark case IDs are rejected.

## Use the Python API

```python
import json
from pathlib import Path
from auditor import audit
sources = json.loads(Path('data/sources.json').read_text(encoding='utf-8'))
claim = {'entity':'Sample Alpha','attribute':'boiling point','value':100,'unit':'°C'}
print(audit(claim, ['S01', 'UNKNOWN'], sources))
```

The claim is supported within the synthetic evidence, while citation status is mixed. The unknown source is flagged separately.

## Custom dataset
Provide JSON arrays matching the example schemas in `data/`. Every source needs a unique `id` and `facts` array. Every benchmark case needs `id`, `category`, `claim`, `citations`, `expected_label`, and `expected_citation_status`. Run:

```sh
python auditor.py --sources custom_sources.json --benchmark custom_cases.json --output report.json
```

The output includes per-case labels, per-citation statuses, supporting and contradicting IDs, label accuracy, citation accuracy and a confusion matrix (rows expected, columns predicted). An empty dataset has null accuracy. Benchmark correctness is measured against supplied expected labels, not external truth.

## Local verification
The included reference run scores 72/72 on both label and citation status. The 25 automated tests cover invalid inputs, unknown/irrelevant/missing citations, mixed citations, conflicting evidence, case normalization, unit mismatch, reproducibility, scoring and CLI output. Conflicting claims are exercised in unit tests, not in the 72-case benchmark. CI is configured but its Windows and Ubuntu runs have passed.

## Limitations and contributions
This is a deterministic structured-data auditor, not a general natural-language fact checker. It does not retrieve web pages, validate URLs or source credibility, extract claims from prose, resolve dates or conflicting source quality, detect semantic entailment, or score actual LLM outputs. Numeric values are matched exactly using Python numeric equality. The synthetic expected labels were generated alongside the cases and reflect the rule design; 100% agreement is a regression check, not empirical hallucination-detection accuracy. Initial implementation, data and documentation were AI-assisted. Independently validate the cases, add your own evidence and document personal contributions before using this project as a portfolio claim.


## Continuous integration

All 25 tests and 72 synthetic claim/citation cases passed on both Windows and Ubuntu. The badge above tracks the current workflow; passing tests do not establish real-world model performance or independent authorship.
