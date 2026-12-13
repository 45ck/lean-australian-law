# Reconcile NSW legislation identifiers

All 1,855 [publisher viewer identifiers](versions.txt) occur in two Parquet encodings from one mirror operator. The [361 additional identifiers](extra.txt) fill the numerical gap to the 2,216 records in the [publisher’s release statistics](https://huggingface.co/datasets/isaacus/open-australian-legal-corpus/tree/ef45e3fec41a960919a31149eee6dab9aa39f725). The additional identifiers are **mirror evidence only**. The metadata comparison and full-text check have separate evidence below. The mirror shares the same upstream and could repeat its errors. The result does not establish currency, legal effect or identity with every record in the publisher's original JSONL.

| Prefix | Viewer | Additional | Both mirror encodings |
|---|---:|---:|---:|
| act | 1,270 | 148 | 1,418 |
| sl | 444 | 158 | 602 |
| epi | 141 | 55 | 196 |

Read both text files as ASCII, one compact version identifier per line. Restore the common `nsw_legislation:` prefix when joining to the corpus. The added Interpretation Act entry is dated 21 November 2024, so it cannot replace the separate historical fixture dated 5 November 2024.

## Reproduce

From the repository root, with Python 3.10+ and curl, run the unit tests without extra dependencies. For the metadata replay use DuckDB in an isolated environment.

```sh
python3 -m unittest discover -s inventory -p test_full.py -v
python3 -m venv .venv
.venv/bin/python -m pip install duckdb==1.4.3
.venv/bin/python inventory/full.py
```

The replay checks SHA-256 and size for six ranges totalling 80,334 bytes. It builds two temporary sparse files and reads only version ID, type, jurisdiction and source. It verifies class and source consistency, checks duplicate IDs before comparing both sets, checks the viewer subset and published counts, then compares the sorted difference and [aggregate report](full.json). The optional `--cache DIR` accepts existing range files named by their lowercase SHA-256 digests. The recorded run used cached HTTP ranges and DuckDB 1.4.3. The range comparison verifies only those bytes. The separate full check verifies one complete file.

## Credit and provenance

The mirror operator Emm9625 published [OALC-subsets](https://huggingface.co/datasets/Emm9625/OALC-subsets/tree/06e1a2bb95d54ab3445eefa4e6f2661dedad2fad/nsw_legislation) and [OALC-subsets-zstd6](https://huggingface.co/datasets/Emm9625/OALC-subsets-zstd6/tree/2ce6ce50685f056ab1ebf6bccd2b53d9d9a01db3). The selected metadata comes from the Isaacus and Umar Butler [Open Australian Legal Corpus](https://doi.org/10.57967/hf/2833) collection. See [source licence](https://huggingface.co/datasets/isaacus/open-australian-legal-corpus/blob/ef45e3fec41a960919a31149eee6dab9aa39f725/LICENCE.md) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We compared factual identifiers, removed the shared namespace and sorted the difference. We distribute no mirror files, judgments or legislative text.

Sourced from the New South Wales Legislation website at 10 March 2025. For the latest information on New South Wales Government legislation please go to [https://www.legislation.nsw.gov.au](https://www.legislation.nsw.gov.au).

## Verify the extracted texts

The [text check](texts.py) uses the same validation rules and heading patterns as the partial inventory. The full input is the NSW legislation Parquet file from Emm9625/OALC-subsets, revision 06e1a2b. The script requires all 71,994,629 bytes and the SHA-256 digest in its [Git LFS record](https://huggingface.co/datasets/Emm9625/OALC-subsets/raw/06e1a2bb95d54ab3445eefa4e6f2661dedad2fad/nsw_legislation/train-00000-of-00001.parquet). No cases or other jurisdictions are needed. The file stays outside version control.

Run the [viewer retrieval](README.md) first to populate the ignored cache. With the virtual environment above, run

```sh
curl -fsSL --max-filesize 71994629 -o inventory/.cache/nsw.parquet https://huggingface.co/datasets/Emm9625/OALC-subsets/resolve/06e1a2bb95d54ab3445eefa4e6f2661dedad2fad/nsw_legislation/train-00000-of-00001.parquet
.venv/bin/python inventory/texts.py inventory/.cache/nsw.parquet
```

The comparison uses SHA-256 over UTF-8 text indexed by exact version ID. It preserves whitespace and Unicode code points. Changing a single trailing space fails the comparison. The reader also checks every input ID against the combined inventory and checks the cached viewer pages against their earlier receipt. No text or individual content hash appears in the [published result](texts.json). The source dates describe this historical snapshot. The tests cannot determine whether the extraction correctly captures statutes, amendments, tables, images or commencement.

## Results and limitations

The whole Parquet file matches its pinned Git LFS SHA-256. Across the 1,855 shared identifiers, the extracted texts match the publisher viewer byte for byte after UTF-8 encoding. The 361 additional texts have no comparable publisher viewer record. The 2,216 extracted bodies comprise 1,597 HTML and 619 PDF source records. The observation dates run from 13 September 2024 to 10 March 2025.

The original viewer checks passed for 2,146 rows. **70 PDF rows failed the date check.** Each has a date in its URL and version identifier while the document date field is null. The reader flags these gaps separately and uses the date from the identifier in a temporary copy solely to exercise the remaining checks. It does not recover a missing date. The reported timing comparison is between the locator date and observation date. Do not infer a commencement date from either field. A successful replay means the recorded exceptions are unchanged. It does not mean every date is verified.
