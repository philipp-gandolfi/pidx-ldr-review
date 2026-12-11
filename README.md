# PIDX LDR review cases

A small independent review of measurement quantities and posting types in the
public PIDX downstream DS 5.02.03 package. It contains synthetic XML examples,
an offline Python checker and recorded results.

## Observation

On 11 December 2026, both LDR examples in the public package validated against
the bundled `LoadingDeliveryReceipt.xsd`. A newly authored normal posting with
a measurement quantity of **−100** also passed that XSD. The business rule in
the BOL Implementation Guidelines, document **04-974-25-50-2023**, pages 1–2,
excludes negative product measurement quantities.

The [PIDX standards page](https://pidx.org/standards/) lists
`VolumeQuantityGTZero.sch` alongside the guideline. The downloaded archive
contains 51 files and 14 well-formed XML examples, but no `.sch` file.

This review is intended to help locate and exercise the existing Schematron
validation. It does not establish a defect in the complete XSD-plus-Schematron
validation chain.

## Cases and recorded results

All nine cases returned the expected result in the local check.

| Synthetic case | Bundled XSD | Review result |
| --- | --- | --- |
| Normal, positive measurement | Pass | Pass |
| Reversal, same BOL, positive measurement | Pass | Pass |
| Correction, positive measurement | Pass | Pass |
| Physical return, positive measurement | Pass | Review operational evidence |
| Normal, negative measurement | Pass | Fail |
| Reversal, negative measurement | Pass | Fail |
| Reversal referencing a different BOL | Pass | Fail against supplied previous posting |
| Zero measurement | Pass | Review operational meaning |
| PostingType 99 | Fail | Fail |

The guideline permits corrections with or without a reference to the original
BOL. The checker does not infer that zero is prohibited from the name of the
Schematron file. Physical movement, authority to reverse, and a complete ledger
history require operational evidence.

Recorded results are in [evidence/results.json](evidence/results.json). The
archive fingerprint and sample inventory are in
[evidence/package_audit.json](evidence/package_audit.json).

## Reproduce

Python 3.12 and lxml 6.1.1 were used. Install the dependency in a virtual
environment, then download and extract the official DS 5.02.03 package from
the [PIDX standards page](https://pidx.org/standards/), subject to its terms.

```sh
python -m pip install -r requirements.txt
python run_checks.py --schema "/path/to/XSD Definitions and Diagrams/LoadingDeliveryReceipt.xsd"
```

To inspect one finding:

```sh
python pidx_check.py fixtures/negative_normal.xml --schema "/path/to/XSD Definitions and Diagrams/LoadingDeliveryReceipt.xsd"
```

Findings include rule identifiers, XML lines and paths, and guideline references.
XSD validity is reported separately from business-rule checks. The program
rejects DTD-bearing inputs and non-finite measurements as explicit implementation
constraints. Omitting `--schema` from the checker leaves XSD validation untested
and the overall result at review or fail.

## Questions for the Downstream Work Group

1. Where is the current `VolumeQuantityGTZero.sch` distributed?
2. Are reference fixtures for PostingTypes 01–03 available?
3. Would these synthetic cases help exercise the intended validation chain?

## Scope and attribution

The official PIDX schemas, guideline and original samples remain with their
publisher and are excluded from this repository. The fixtures here were
independently authored using synthetic identifiers and quantities.

This is an independent contribution by Philipp Gandolfi. It has not been
reviewed or endorsed by PIDX. Results are local technical checks; operational
deployment and financial benefits have not been measured. A reviewer should
agree the identity, sequencing and ledger rules before operational use.
