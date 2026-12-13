# Reconstruct Commonwealth s 15AA

For [Acts Interpretation Act 1901, s 15AA](https://www.legislation.gov.au/C1901A00002/2024-12-11/2024-12-11/text/original/epub/OEBPS/document_1/document_1.html), each of three textual changes in endnote 4 through 11 December 2024 can be reproduced from its amending Act. This check compares the reconstructed section with the official compilation separately retrieved for the effective day. The [source manifest](register.json) pins the nine Register responses by SHA-256. The [receipt](report.json) records the patch operands, inputs and results by hash.

| Effective day | Source instruction | Result in normalised characters |
| --- | --- | --- |
| 12 June 1981 | [Statute Law Revision Act 1981, Sch 1](https://www.legislation.gov.au/C2004A02439/asmade/1981-06-12/text/original/epub/OEBPS/document_1/document_1.html) inserts s 15AA after s 15A. | 0 → 618 |
| 12 June 1984 | [Acts Interpretation Amendment Act 1984, s 6](https://www.legislation.gov.au/C2004A02891/asmade/1984-05-15/text/original/pdf#page=4) omits subsection (2). Subsection (1) keeps its number. | 618 → 331 |
| 27 December 2011 | [Acts Interpretation Amendment Act 2011, Sch 1 item 23](https://www.legislation.gov.au/C2011A00046/asmade/2011-06-27/text/original/epub/OEBPS/document_1/document_1.html) replaces the whole section. | 331 → 293 |

## Reproduce

Run from the public repository root. The first two commands work offline. The third command uses the [event ledger](../research/changes.json) and downloads missing public XHTML files to the ignored cache. Omit `--fetch` after the first download. A change in source bytes stops the run. Check the archived edition and page markup before revising a pin.

```sh
python3 -m unittest discover -s amendments -v
python3 -m amendments.control
python3 -m amendments.reconstruct --fetch
```

For each event, the program checks the day before and the effective day. A URL date selects a point in time and can return an earlier compilation. The program finds the section between its neighbours in the body, separately from the contents and endnotes. It requires the prior reconstruction to match the next starting text. The insertion and replacement take their content from the amending law. The omission takes its subsection number from the amending law and edits the previous text. Each comparison preserves the heading and numbered subsections.

The extractor removes markup, decodes entities and collapses whitespace. The 1981 instruction puts the heading first, wraps inserted text in quotation marks and hyphenates the word subsection. The extractor reorders the section label and heading, removes the enclosing quotation conventions and normalises that spelling to match the compilation. Equality concerns this representation. Two negative controls remove the input digest check and the result comparison separately. Each fault must fail its named test.

## Limits

The three operations use explicit patterns for this section. The program does not infer amendment instructions in arbitrary drafting styles. Intermediate periods rely on the recorded amendment history and the tested endpoints. The dates are supplied by the research ledger. This run cannot decide commencement conditions, application, savings, transition or interpretation in a matter.

Commonwealth legislation © Commonwealth of Australia, sourced from the [Federal Register of Legislation](https://www.legislation.gov.au/help-and-resources/using-the-legislation-register/data-share-and-reuse). This repository stores links, hashes, parsing markers and original code. The full legislative texts stay in the local cache. The reconstruction is unofficial.

## Independently apply the edits in Lean

[The Lean text model](../LexAustralis/TextEdit.lean) applies each insertion, final subsection omission or substitution to the actual normalised strings. It accepts a step only if its input matches the last result and its output matches the separately loaded compilation. The [Python driver](lean_check.py) supplies the operands and independent expected output from the same pinned source extraction. The readers share the markup and instruction parser.

```sh
lake build LexAustralis.TextEdit
python3 -m amendments.lean_check
python3 -m amendments.lean_check --cache amendments/.cache
```

The default run uses synthetic text. With the nine official files present, the [recorded checks](lean.json) also use the historical section. For each series the driver runs a valid chain, nine chains with one altered input, operand or result, then a clean restart. All 33 outputs agree for each series, including 18 rejections. The [proofs](../TextAudit.lean) check the adjacent text requirement, rejection of gaps and errors, and composition of two sequences of edits.

The [NSW reconstruction](new_south_wales/README.md) tests two other consolidations with Python and records a difference in rule 67.
