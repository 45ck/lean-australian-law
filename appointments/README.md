# NSW appointment evidence

## Result

Eleven original section 2 appointment notices were located. Ten dates are
eligible for binding to the selected historical commencement clauses. One
notice is held because the Gazette publication date follows the appointed day.
No compilation date has been assigned. This work does not establish every
historical amendment, every commencement event, or the legal effect of every
provision.

| Act | Appointed day | Gazette publication | Result |
| --- | --- | --- | --- |
| Jurisdiction of Courts (Foreign Land) 1989 No 190 | 1990-10-05 | 1990-09-28, No 120 | Bind |
| Bank Integration 1992 No 80 | 1993-02-01 | 1993-01-29, No 9 p 265 | Bind |
| Commonwealth Powers (State Banking) 1992 No 104 | 1993-01-11 | 1993-01-08, No 1 p 1 | Bind |
| Choice of Law (Limitation Periods) 1993 No 94 | 1993-12-03 | 1993-12-03, No 134 p 7067 | Bind, with separate Act number crosswalk |
| Wagga Wagga Racecourse 1993 No 109 | 1994-04-22 | 1994-05-06, No 65 p 2004 | Hold |
| Uncollected Goods 1995 No 68 | 1996-03-15 | 1996-03-15, No 33 p 1083 | Bind |
| Hawkesbury Racecourse 1996 No 74 | 1999-07-02 | 1999-07-02, No 76 p 4607 | Bind |
| Trans-Tasman Mutual Recognition (New South Wales) 1996 No 102 | 1996-12-04 | 1996-12-04, No 142 p 7863 | Bind |
| Australian Mutual Provident Society (Demutualisation and Reconstruction) 1997 No 56 | 1997-08-11 | 1997-08-08, No 88 p 6087 | Bind |
| Marine Safety Legislation (Lakes Hume and Mulwala) 2001 No 78 | 2001-12-01 | 2001-11-30, No 184 p 9491 | Bind |
| Royal Blind Society (Merger) 2005 No 87 | 2005-12-16 | 2005-12-16, No 157 p 10881 | Bind |

Every row has a source URL, exact extraction hash, clause span and clause hash
in `receipts.json`. Its historical archive identity, body hash and source clause
are also pinned. Dates refer to appointment or publication events. They do not
identify the exact edition of an earlier downloaded compilation.

## Evidence and limits

Two Gazette PDFs were downloaded in full. Their byte hashes and `pdftotext
-layout` page hashes can be replayed. The Foreign Land proclamation was read
from the official NSW as-made PDF through web extraction; its hash is an
extraction hash, not a PDF byte hash.

Eight earlier notices were read in the National Library of Australia's Trove
Gazette collection. The Gazette image was inspected for the Act title, year,
section and appointed day. Where printed, the Act number was also checked.
The saved text contains the exact visible metadata and article excerpt, joined
by a blank line. Navigation, other articles and unrelated pages were omitted.
Neither the original Trove PDF bytes nor screenshot bytes are pinned. Image
observations are an AI reading of the scan, not an independent legal review.

Three operative OCR errors were corrected after reading the images. The raw
OCR remains unchanged in `text/`; each replacement has an explicit span and
is applied only to the normalised parser input:

| Notice | OCR | Image reading |
| --- | --- | --- |
| Bank Integration | `section 2 of die Bank` | `section 2 of the Bank` |
| Wagga Wagga Racecourse | `day (Mi which` | `day on which` |
| AMP | `Demutualisathn` | `Demutualisation` |

The Choice of Law Gazette notice does not print the Act number. The separate
official as-made Act title page identifies the exact title as No 94 of 1993.
That excerpt, source URL and hash are checked before its appointment can bind.

The Wagga Wagga scan appoints 22 April 1994 and displays Gazette publication
on 6 May 1994. The parser preserves both dates. `observed()` returns the raw
appointed day; `checked()` and `bound()` exclude the notice based on the two
dates, even if its hold label is removed. Searches for an earlier notice and a
corrigendum did not recover either. Those searches were not an exhaustive
review of every issue. Neither 22 April nor 6 May has been selected as the
legal commencement date. An earlier publication or the historically applicable
publication rule must be established first.

## Publication supplements

`publication_receipts.json` contains two full legislative PDFs that add exact
title, instrument number and publication date to the existing Parliament
title/day observations:

| Instrument | Publication day | Host of legislative copy |
| --- | --- | --- |
| Petroleum (Offshore) Regulation 2016 No 499 | 2016-08-12 | FAO, copy of NSW PCO print |
| Children (Interstate Transfer of Offenders) Regulation 2020 No 122 | 2020-04-03 | Law Society of NSW, copy of as-made instrument |

The full PDF bytes and text extractions are hashed. These are legislative
copies hosted by named third parties; they are not direct NSW legislation
server receipts. The earlier Parliament evidence remains in place.

`regional_identity.json` records a third, primary identity check. NSW Parliament
Statutory Instruments No 97, 13 November 2018, page 5 explicitly pairs
Regional Development Regulation 2018 with number 2018-511. The document places
the instrument in the publication week beginning 27 August. It does not give
the exact day in that row. `publications.identity_checked()` checks this
crosswalk against the separate existing 31 August 2018 observation. It returns
the evidence record, not a new independent exact-day event.

No new exact-number primary source was recovered for Electricity Network
Assets Regulation 2016 No 435 or Electricity Generator Assets Regulation 2016
No 630. Their earlier observations retain their stated limits.

## Integration

Run from the public repository root. Both functions below return maps from a
catalogue ordinal to lists of `(event_kind, ISO_day, source_kind, source_URL)`.
Extend existing evidence lists so any disagreement remains a conflict.

```python
from appointments.check import bound as appointment_evidence
from appointments.publications import bound as publication_evidence

for source in (appointment_evidence(rows, keys), publication_evidence(rows, keys)):
    for ordinal, events in source.items():
        facts.setdefault(ordinal, []).extend(events)
```

The functions bind only the exact editions recorded in the manifest. A
different date, title, number, section, source host or archive key fails the
relevant check. Partial commencement and section 6 appointments are outside
this whole-Act rule.

## Replay

The text receipts replay offline. Full PDF verification requires the four
cached files. `fetch` obtains only those known URLs and checks their exact
hashes before writing a missing cache file. It stops on an access error or
changed source.

```sh
python3 -m unittest appointments.test_check appointments.test_publications -v
python3 -m appointments.mutations
python3 -m appointments.check
python3 -m appointments.publications
python3 -m appointments.fetch
python3 -m appointments.check --books ../books --pdf-cache --lean
python3 -m appointments.publications --books ../books --pdf-cache --lean
```

Use the repository's pinned Lean installation on `PATH` for the last two
commands. The observed run used `/tmp/lawfull/lean-4.35.0-linux/bin`.

`evidence.json` records the final command results. The authority and Act-number
tests first fail against deliberately defective parser copies, then pass
against the final parser. The Lean comparison supplies missing, single,
duplicate and conflicting observations for each of the ten appointment and
two publication candidates: 48 queries in total. It checks agreement within
the existing commencement model. It does not prove source authenticity,
completeness of legislative coverage, legal interpretation or professional
approval.

`capture.py` reproduces the eight Trove text files and their manifests from
the saved observed passages and the selected archive. It performs no network
request and does not claim to repeat the original visual inspection.
