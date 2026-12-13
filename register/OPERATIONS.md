# Amendment and transition review queue

The [76 bill PDFs](RECENT.md) yield **4,955 text matches** on 1,297 pages. The scan looks for words that may identify a drafting instruction, effective date or transition. It cannot establish what an Act changed or when a rule took effect. One instruction can generate several matches. A single edit can apply to many provisions.

| Cue group | Count | Question for review |
| --- | ---: | --- |
| Omit | 1,562 | Which exact words or units would disappear? |
| Insert instead | 1,131 | What omitted material would the new text replace? |
| Other insert | 987 | Which instrument, location and prior edition does this change? |
| Renumber, relocate, substitute | 4, 1, 0 | Which identities and cross-references survive the move? |
| Repeal | 31 | Is the term an instruction, a heading or a historical reference? |
| Start and end | 150, 40 | What event, proclamation or expiry limits operation? |
| Transition and preservation | 312, 20 | Which former rules or proceedings survive? |
| Application and validation | 529, 188 | Which circumstances or earlier actions does the rule cover? |

The [register](operations.json) records the Parliament bill ID, number of pages, number of hits, SHA-256 of ordered hit records and counts in the listed column order. Join the ID to [document evidence](recent.json) for the source PDF, recorded stage and Act identifier. Retain the two stage exceptions in [the source notes](RECENT.md). A digest commits to the detected spans, including their positions and cue words. The inputs also have independent file and [extracted page hashes](pages.json).

## Reproduce the coordinates

Complete the PDF download and install PyMuPDF as described in [RECENT.md](RECENT.md). From the repository root, run

```sh
python3 -m unittest discover -s register -p test_operations.py -v
.venv/bin/python register/operations.py register/.cache/bills
.venv/bin/python register/operations.py register/.cache/bills --detail 18809
.venv/bin/python register/operations.py register/.cache/bills --detail all > register/.cache/hits.jsonl
.venv/bin/python register/operations.py register/.cache/bills --sample
```

Each detail record uses the one-based PDF page and a zero-based, half-open Python character interval in PyMuPDF's default page text. For a verified PDF, use `doc[page-1].get_text()[start:stop]`. Positions include extracted line breaks and page headers. The stage comes from the parliamentary listing. The optional `--cached-text` mode reads one UTF-8 file per bill ID, with no filename extension and form feeds between pages. It verifies the page count and joined text hash first.

[Bill 18809](https://www.parliament.nsw.gov.au/parliamentary-business/bills/bill-details?billId=18809) yielded 44 cues. Page 4 includes an omission at [1920,1924) followed by an insertion at [1939,1953) on the same extracted line. Compare the printed schedule and the surrounding words before relating these spans. Two additional page 9 cues at [202,209) and [214,226) are in a single heading. They must not become two operative transition rules.

## Try to disprove coverage

The parser uses ordered, non-overlapping regular expressions on each page. Of the matches, 3,502 began an extracted line, 264 followed a period on that line and 1,189 occurred elsewhere. The line-only mutation loses an inline replacement. The named regression fails for that reason and passes on the original scanner.

The sample checks bills at positions 1, 11, 21, 31, 41, 51, 61 and 71 in Act number order. A second PDF reader, Poppler pdftotext 25.03.0 with layout preservation, agreed with PyMuPDF on case-sensitive counts of four separate words in each sampled file. The totals were 281 Insert, 192 Omit, zero Renumber and zero Repeal. Both readers used the same PDFs. This limited agreement does not show that either captured all instructions.

Ambiguities include table-of-contents entries, repeated headings, quoted draft text and ordinary uses of application or timing terms. An instruction spanning pages can be missed. A negative condition can reverse the apparent effect of a nearby match. Dates, target addresses, saved rights, retrospective effects and dependent instruments require review against the authoritative Act and relevant prior versions. No match authorises a text edit.
