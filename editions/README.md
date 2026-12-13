# Which date belongs to a PDF?

All 70 original [source dates](../dates/events.json) remain null. The [comparison](results.json) records separate evidence for the date an instrument appeared, when a clause says it begins, and when a named external edition was current. None of those fields alone can date the particular captured text.

| What we checked on 14 December 2026 | Finding |
| --- | --- |
| Extracted bodies | The 70 historical body hashes agree with the event ledger. |
| As-made comparison | 49 official as-made texts share 147 exact normalised spans with the archived texts. Each pair has one span in each third of the archive text. |
| Official edition labels | 71 separately identified NSW water and floodplain PDF versions across 50 IDs. The first page supplies each version date. |
| Commencement conditions | 75 dated candidates across 64 records. 35 records needed a separately sourced reading of an OCR character. |

[Parliamentary Counsel](https://pco.nsw.gov.au/accessing-legislation.html) explains that as-made PDFs preserve the original instrument. A consolidation date does not apply to an original as-made instrument. The [annual report, p 32](https://pco.nsw.gov.au/corporate/2024-25_PCO_Annual_Report.pdf#page=32) also describes PDF downloads of consolidated legislation. Neither the file format nor a partial match to the original settles the edition of a transcription. We could read indexed NSW texts, but the NSW legislation host refused direct file downloads here. We cannot attest to full PDF identity or classify any of the 70 as definitively as-made.

## Examples to check

* [Barwon-Darling 2012](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2012-488) has separate [14 July 2023](https://legislation.nsw.gov.au/file/2012-488-20230714.pdf#page=1) and [4 October 2024](https://legislation.nsw.gov.au/file/2012-488%2020241004.pdf#page=1) edition labels. An ID alone cannot choose between them. Later amendments or title changes may affect a match.
* The [Gwydir order, cl 2 and Sch 1 cl 3](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2020-342) illustrates the two levels. The order starts on publication, 30 June 2020. The plan specifies 1 July 2020. Nine pairs in the cohort have this one-day difference. An additional order and plan share a publication trigger.
* The [2021 transitional order, cl 2](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2021-790) has a default date and a later date for three provisions. The [Macleay plan, cl 3](https://legislation.nsw.gov.au/file/2016-385-20230701.pdf#page=7) confirms that a vertical bar in a commencement day should read 1. We require supporting evidence for each correction.
* The Barwon-Darling **2017** conflict remains. The captured plan specifies 29 June, while the [agency table](https://www.water.nsw.gov.au/our-work/floodplain-management/floodplain-management-plans) gives 30 June. The candidate reflects the wording only. Do not assume legal effect before publication.

The six records without a supported local match are act-1993-031, epi-1993-0320, sl-1998-0369, sl-2001-0229, sl-2001-0338 and sl-2013-0367. The last depends on another instrument. A partial match for act-2014-038 applies only to Schedule 2. The extractor checks specific forms of wording and cannot settle proclamation chains, legal overrides, expiry or amendments.

## Replay

Run from the repository root. The first two commands require no source downloads. The third uses the [local archive](../whole/README.md).

```sh
python3 -m unittest editions.test_check -v
python3 -m editions.check
python3 -m editions.check --books local/books
```

The summary check validates identifiers, counts and links. Removing the guard against backfilling a compilation date failed the substitution test. Restoring the guard passed. The archive replay recomputes the body hashes, local anchors and rules. Rule columns give the subject, method, date, character offset and length in whitespace-collapsed text. Offsets start at zero. Dates derived by publication or assent use the earlier event ledger.

The external table stores links and transcribed first-page dates, with no claim of latest status. The anchors store offsets and SHA-256 of 96 consecutive characters after lowercasing and removing everything except ASCII letters and digits. Review an anchor by locating that substring in the same normalised official PDF. The optional references flag accepts a directory with one webID.json per matched ID, for example webact-1993-031.json. Each contains the original URL under url and an ordered object of extracted lines under lines. Replaying the original transient line samples rechecks the sampling procedure. Other readers can split lines differently. Source texts are excluded. For licensing and attribution see the [archive notices](../whole/README.md#provenance-and-rights). Source material © State of New South Wales.
