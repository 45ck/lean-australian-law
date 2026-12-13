# Checking 124 NSW source texts in Lean

This supplement checks what text a specific PDF supplied. It keeps the [Parliament files](../register/RECENT.md), [Legal Profession Admission Board rules and Gazette issues](../register/AGENCY.md) separate from the main legislation collection. No result here establishes legal force, valid commencement, complete amendment history or equivalence between a bill and an enacted Act.

| Category | Recorded source status | Records |
| --- | --- | ---: |
| Bill | Parliament lists the passed stage and the first page has the heading | 74 |
| Bill | Parliament lists the passed stage, but bill 18916 lacks the expected heading | 1 |
| Bill | Parliament lists bill 18927 as a second print | 1 |
| Board | Rules, revisions, amendments and corrections | 41 |
| Gazette | Whole issues linked by the Resources Regulator | 7 |

The 124 records include two Board links with identical PDF bytes. There are 123 distinct PDF hashes. Counting each source link separately gives **1,531 pages, 41,230,027 PDF bytes and 2,583,927 extracted UTF-8 bytes**. One Gazette issue can contain multiple notices. The count measures source records.

## Reproduce

Run from the project root with Lean 4.35.0, Python 3.11 or later and PyMuPDF 1.26.6. Populate the local caches using the commands in the two register guides above. The standard tests use small synthetic fixtures and need no PDF library.

```sh
python3 -m unittest whole.test_supplement -v
python3 -m whole.supplement
```

[The extractor](supplement.py) verifies each PDF length and SHA-256 against [the bills](../register/recent.json) or [the agency register](../register/agency.json). It joins the pages with a single form feed in document order and verifies the page counts and UTF-8 digests, using the [bill text receipts](../register/pages.json) or the corresponding agency entries. It also repeats the bill heading check. It writes the framed texts to a temporary directory, which it removes after the check.

[The Lean reader](../NSWSources.lean) builds one closed definition per record. Each definition stores its category, bill stage where applicable, source identifier, PDF digest and complete extracted body. The [type](../LexAustralis/Supplement.lean) is independent of the legislation model. Board and Gazette identifiers map to filenames in the pinned agency register. Bill identifiers map to parliamentary bill numbers.

The reader asks the kernel to check each declaration in isolation, then reads back its type and value. As a negative control it first submits the same expression with the wrong type, `Nat`, and requires rejection. Python checks the return code, exact counts, confirmation of the negative control and byte-for-byte replay against the temporary archive. The final [receipt](supplement.json) binds the source manifests, category counts and framed bytes. Only use `--record` after reviewing a deliberate change to these inputs.

These checks preserve the extracted strings. PDF text extraction can lose layout, graphics, amendments shown by formatting or parts of tables. No PDF, extracted text or generated declaration containing the text is committed.
