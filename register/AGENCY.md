# Two NSW agency collections

The [Legal Profession Admission Board](https://lpab.nsw.gov.au/publications-resources/legislation-and-rules.html)
listed 41 distinct PDF URLs under its rules directory. These include 40 distinct files by SHA-256 and
154 pages counting both copies. The collection includes past versions, amendments and corrections.
The NSW Admission Board Rules PDF shows a revision date of 30 June 2026. The Public Notaries
Appointment Rules PDF records an update as at 3 July 2026. An update date does not establish commencement.
Check later notices and corrections before using either PDF for a decision.

The [Resources Regulator](https://www.resources.nsw.gov.au/resources-regulator/safety/advice-and-resources/gazettals/current-and-force)
listed 45 rows as current and in force. Eight links under the 2025 and 2026 Gazette directories
point to seven issues. We checked all 80 pages of those issues for extractable text.
Earlier issues have index metadata only. The agency designation does not independently verify legal effect.
These two collections cover part of NSW law.

## Replay

Run these commands from the repository root with curl and PyMuPDF 1.26.6 installed.

```sh
python3 -B register/agency.py register/.cache --fetch
python3 -B register/agency.py register/.cache
python3 -BS -m unittest discover -s register -p test_agency.py
```

The first command fetches missing files. Use an empty directory for a fresh check.
The second command checks the local files. Each PDF has a digest of the original bytes
and a second digest of the UTF-8 page strings joined by a form feed.
A change to the index bytes prints a warning. A changed parsed record or PDF fails the check.
The title digest uses the fourth column after HTML tag removal, entity decoding and whitespace
normalisation. No page returned empty text. Text extraction can still omit marks or change reading order.
