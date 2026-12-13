# NSW historical inventory from the partial viewer

For the full set of 2,216 identifiers, see [the mirror comparison](FULL.md). This page describes only the publisher viewer sample.

The [Open Australian Legal Corpus](https://huggingface.co/datasets/isaacus/open-australian-legal-corpus/tree/ef45e3fec41a960919a31149eee6dab9aa39f725) reports 2,216 NSW legislative records. Its partial dataset viewer returned 1,855. This checks 83.7% of the publisher's historical collection. The viewer omitted 361 records. The separate mirror comparison accounts for their identifiers.

| Class | Publisher | Checked | Outside viewer |
|---|---:|---:|---:|
| Primary legislation | 1,418 | 1,270 | 148 |
| Secondary legislation | 798 | 585 | 213 |

The secondary rows comprise 444 `sl` identifiers and 141 `epi` identifiers. The sample includes 549 undated as-made PDFs. Do not treat these as active consolidated versions. The remaining 1,306 records have dated HTML versions. The [NSW Parliamentary Counsel’s Office](https://pco.nsw.gov.au/accessing-legislation.html) explains how as-made and consolidated versions differ.

## Reproduce

From the project root, use Python 3.10 or later. The first command runs synthetic tests. The second requests only rows marked `source = nsw_legislation` through the public Hugging Face filter API. It uses 19 requests and saves around 130 MB to the ignored `inventory/.cache` directory. The last two commands verify the cache and identifier list offline.

```sh
python3 -m unittest discover -s inventory -v
python3 inventory/check.py --fetch
python3 inventory/check.py
python3 inventory/ids.py
```

The official viewer endpoint follows the dataset's current revision. A new revision stops a fresh fetch. A publisher change to byte formatting or page order may also break replay. To keep a historical run reproducible, retain the local cache securely. The [aggregate evidence](report.json) contains a SHA-256 digest of the concatenated raw SHA-256 page digests, ordered by offset. The [version list](versions.txt) records one identifier per line, in ASCII sort order, with the shared `nsw_legislation:` prefix removed. The cached texts are excluded. The viewer rows record observations from 13 to 14 September 2024, earlier than the March 2025 corpus release. The 361 unseen records may differ systematically from this subset.

## What the check establishes

The reader rejects incomplete or truncated pages, repeated or unordered row numbers, duplicate version identifiers, unrelated sources, jurisdiction errors, unsupported types, date disagreement, mismatched URLs and missing text. Date checks compare the recorded version and observation. They do not establish commencement. It found 20,405 candidate numbered headings at the start of lines in 1,025 documents. Such matches can include headings within schedules or contents, and OCR may miss others. These counts measure patterns in text, not legally operative provisions.

One independent comparison used the [official Government Advertising Act 2011 No 35 PDF, pages 1–3](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2024-01-29/act-2011-035) and [Parliament's bill record](https://www.parliament.nsw.gov.au/parliamentary-business/bills/bill-details?billId=559). The corpus entry `nsw_legislation:2021-07-01/act-2011-035` matches the Act number and version date in the PDF. Parts 1–4, sections 1–16 and Schedules 1–2 also appear in sequence in both sources. The PDF marks Schedule 2 repealed. Heading presence alone therefore cannot establish that a provision is active. The other records have no independent text verification in this check.

## Attribution

Isaacus and Umar Butler, [Open Australian Legal Corpus](https://doi.org/10.57967/hf/2833), release 7.1.0. [Licence and source notices](https://huggingface.co/datasets/isaacus/open-australian-legal-corpus/blob/ef45e3fec41a960919a31149eee6dab9aa39f725/LICENCE.md). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected the NSW legislative records exposed by the viewer and calculated new aggregate counts.

Sourced from the New South Wales Legislation website at 10 March 2025. For the latest information on New South Wales Government legislation please go to [https://www.legislation.nsw.gov.au](https://www.legislation.nsw.gov.au).
