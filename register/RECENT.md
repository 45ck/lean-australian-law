# Which 2026 bill texts can we reproduce?

The NSW Parliament [assent list](https://www.parliament.nsw.gov.au/parliamentary-business/bills/assented-bills) reported 76 records for Act year 2026 when checked on 14 December (Sydney). For each entry we checked the bill ID, Act number, assent date and Parliament's recorded status on its detail page. We downloaded all 76 bill PDFs from the public links on those pages and recorded [the published title, listing stage, source link, byte count and SHA-256](recent.json).

Treat these as **parliamentary bill texts**. The [NSW Parliamentary Counsel's Office](https://pco.nsw.gov.au/accessing-legislation.html) separately publishes the law as made and as consolidated. No comparison with those editions was possible here. An assent notice in the [4 December Gazette, No 506](https://gazette.nsw.gov.au/gazette/2026/12/2026-12_506-gazette.pdf) illustrates the difference between notice of an event and the full enacted text. A missing Gazette field only records that Parliament did not supply that field in the captured detail record.

| Parliamentary label | First page includes “Passed by both Houses” | Count |
| --- | --- | ---: |
| Passed by both Houses | Yes | 74 |
| Passed by both Houses | No, [Energy and Utilities Administration Amendment Bill](https://www.parliament.nsw.gov.au/parliamentary-business/bills/bill-details?billId=18916) | 1 |
| Second Print | No, [Electoral Funding Amendment (Advance Payments) Bill](https://www.parliament.nsw.gov.au/parliamentary-business/bills/bill-details?billId=18927) | 1 |

The first-page check compares the extracted words after whitespace normalisation. The missing heading for bill 18916 leaves its textual stage uncertain. The program keeps bill 18927 as a second print. Some bills retain the year of introduction in the Parliament title even when assent occurred the next year.

## Reproduce

From the repository root, use Python 3.11+ and curl. The first command tests the matching rules offline. The second retrieves missing records to an ignored folder. Later runs can omit `--fetch` to use that cache. Refresh in a new directory so the earlier observation is preserved.

```sh
python3 -m unittest discover -s register -v
python3 register/recent.py register/.cache/bills --fetch
python3 -m venv .venv
.venv/bin/python -m pip install PyMuPDF==1.26.6
.venv/bin/python register/recent.py register/.cache/bills --text
```

[Extract receipts](pages.json) cover 1,297 pages in 76 distinct files. The files total 20,935,424 bytes. Every page yielded nonblank text. The extraction counted 2,184,186 characters including headers and footers. The digest for each bill uses UTF-8 text in page order, separated by a single form feed. No page text is committed. These checks cannot establish transcription accuracy, equivalence with the Act, commencement, application or legal effect.

Source metadata and linked documents © State of New South Wales, Parliament of New South Wales. This is independent research. Consult the [official NSW legislation website](https://legislation.nsw.gov.au/) for authoritative legislation.
