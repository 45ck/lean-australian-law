# Check an NSW reference to a Commonwealth Act

Do two sections numbered 2(2) refer to the same provision? This example checks a reference in the **Interpretation Act 1987 No 15 (NSW)**. The citation in s 2(4)(b) explicitly selects the Commonwealth Act. A lookup by section number alone would also find a local s 2(2).

## Reproduce the check

Run from the project root with Python 3.10 or later. The default run uses only the standard library and the two selected citation spans in [snapshot.json](snapshot.json).

```sh
python3 nsw/references.py --as-of 2024-11-05
python3 -m unittest discover -s nsw -p 'test_*.py' -v
```

The JSON result lists twelve references. Each includes a source page, a SHA-256 digest of the selected UTF-8 text, a jurisdiction, an instrument and a provision. A successful lookup supplies the target page. Exit code 0 means every selected target appears in the small index. Code 1 means at least one target is unknown. Code 2 means an input, date or parsing failure.

## Source record

* The [NSW Parliamentary Counsel’s Office historical PDF](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2024-11-05/act-1987-015#page=7) covers 9 August to 20 November 2024 inclusive. Page 7 contains s 2(4)(b). [Page 8](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2024-11-05/act-1987-015#page=8) contains the eleven local references in s 5(6). The numbers and pages of their targets come from the contents on pages 3–5. The fixture records the two reference spans with line breaks replaced by spaces. Source credit goes to the State of New South Wales.
* The [Federal Register of Legislation, authorised version C2004A02993](https://www.legislation.gov.au/C2004A02993/asmade/1984-01-22/text/original/pdf#page=3) shows the **Australian Citizenship Amendment Act 1984 (Cth)** as made, s 2(2), on page 3. The version path is the Register's identifier. The check infers no commencement date from that path.

For a separate source check, save the linked NSW PDF locally. Poppler's optional `pdftotext` converts it to UTF-8 with page breaks. Keep the original page breaks.

```sh
pdftotext -enc UTF-8 nsw.pdf nsw.txt
python3 nsw/references.py --nsw-text nsw.txt
```

This checks the title, version and both selected citation spans against pages 7 and 8. The export digest covers the text input. It does not authenticate the PDF. The two spans were also checked against page text from the official PDF during development. Different PDF extraction tools can change the layout. Inspect any mismatch against the source.

## Limits

The index is manually curated. The program reads a named Commonwealth Act reference and a list of NSW sections. It rejects unsupported syntax and dates outside this NSW version. An unknown target requires further research. A listed target establishes only a structural match in the selected material. No check here establishes legal effect, validity, current force or an error in legislation.

The [NSW Parliamentary Counsel’s Office annual report, page 36](https://pco.nsw.gov.au/corporate/2022-23_PCO_Annual_Report.pdf#page=36) describes historical searches, XML downloads and PDF access. This example performs no scraping and includes no bulk legislative text. Review current source-specific terms before redistributing further material.
