# What the 70 dated PDF links mean

All 70 PDF links with a missing document date point to **10 March 2025**. That is also their Sydney collection day. Reading it as a version date would give the 1993 Impounding Act and a 2022 water plan the same apparent start date.

The [Isaacus collector source on the collection day](https://github.com/isaacus-dev/open-australian-legal-corpus-creator/blob/5e7d65b2bdf9e7e1c52cdb7be34cc86f0a5d9760/src/oalc_creator/scrapers/nsw_legislation.py#L82-L130) assigns the extracted point in time to the HTML date field. For a PDF response in the dated-link branch, it builds the locator from the current NSW date and leaves the date field empty. This explains the observations. We have no build log proving exactly which revision ran. [NSW Parliamentary Counsel](https://pco.nsw.gov.au/accessing-legislation.html) distinguishes static PDFs from the dynamic collection of consolidated legislation.

## Results

| Event identified | Records | Source |
| --- | ---: | --- |
| Royal assent | 3 | Explicit assent stamp in each Act |
| Publication on the legislation website | 59 | Published LW label |
| Gazette publication | 7 | Gazette number and date |
| Publication deemed for one statutory purpose | 1 | Road Transport transitional provisions and proclamation |

[The event register](events.json) records 70 historical events with SHA-256 of the extracted UTF-8 text. Each start is a zero-based Unicode character offset and each length counts characters. For the transport entry the location identifies the parent schedule. [The comparison file](official.json) pairs each record with an official NSW source and the event date read there. Some links point to current pages that may change. Both collections draw on NSW material. Matching dates do not independently establish the accuracy of a complete text.

**Leave all 70 source dates null.** The separate event dates resolve the identifiable historical event. They give no date of consolidation, general commencement, repeal or application to a case. The other 549 as-made PDF records are a different cohort. The [historical inventory](../inventory/FULL.md) retains the original strict check and the 70 exceptions.

## Why date types matter

* The [Barwon-Darling instrument history, p 73](https://legislation.nsw.gov.au/file/2017-328.pdf#page=73) records website publication on 30 June 2017 and a commencement entry of 29 June 2017. The [water agency table](https://www.water.nsw.gov.au/our-work/floodplain-management/floodplain-management-plans) lists commencement on 30 June. The publication date is the only result in this dataset. The disagreement requires review.
* [Gazette No 18, notice n2018-485](https://gazette.nsw.gov.au/gazette/2018/2/2018-18.pdf#page=4) records the Air Transport Order in a Gazette dated 16 February 2018. The order has a different making date and expressly provides for commencement on 29 March 2018.
* The 2013 Road Transport (General) Regulation points to Schedule 3 of the [Road Transport (Statutory Rules) Act 2013 No 20, ss 2–3](https://legislation.nsw.gov.au/view/pdf/asmade/act-2013-20#page=3). Section 3(2)(c) describes the effect of Schedule 4 clause 9 of the Road Transport Act 2013 for section 10 of the Subordinate Legislation Act 1989. The repeal day follows Schedule 1 of the Road Transport Legislation (Repeal and Amendment) Act 2013. [Proclamation 2013 No 329](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2013-329#page=1) appoints 1 July 2013. This single hand-coded derivation records only that deemed publication date.

## Reproduce

From the repository root run the standard-library checks. The mutation deliberately replaces publication day with collection day. The named test must reject that change before passing on the restored function.

```sh
python3 -m dates.recover
python3 -m unittest dates.test_recover -v
python3 -m dates.test_recover
```

For a full replay, obtain the pinned NSW-only file and DuckDB as described in [the inventory procedure](../inventory/FULL.md). Then run

```sh
.venv/bin/python -m dates.recover --parquet inventory/.cache/nsw.parquet
```

The script verifies the complete file digest, selects the exact cohort and reproduces the event register. It checks the supplied official observations offline. A reviewer must revisit the links to check those transcriptions. It does not treat an unlabelled date, a conflicting date or a locator as a substitute for a publication stamp.

The [source, mirror and licence notices](../inventory/FULL.md) apply. We derived event metadata from the Isaacus and Umar Butler Open Australian Legal Corpus. No PDF or extracted body is redistributed here.

Sourced from the New South Wales Legislation website at 10 March 2025. For the latest information on New South Wales Government legislation please go to [https://www.legislation.nsw.gov.au](https://www.legislation.nsw.gov.au).

## Check individual instruments in Lean

```sh
lake build LexAustralis.Observations
python3 -m dates.census
lake env lean --run NSWCheck.lean act-1993-031 act-2026-075
```

The [Lean join](../LexAustralis/Observations.lean) combines the NSW keys in the compiled catalogue, the December discovery list, the parliamentary assent list and the [70 dated events](events.tsv). The [independent comparison](census.py) starts with the two original historical text inventories. All [2,689 distinct IDs](census.json) agreed in every column. This is a union of observations across dates and sources.

The nine tab-separated fields are instrument ID, historical locator, menu listing, parliamentary assent day, bill number, PDF assent, website publication, Gazette publication and limited deemed publication. A dash means there is no observation in that field. The historical locator can be the literal marker asmade. An unknown requested ID fails. Omit both IDs to print all rows.

[Three theorems](../ObservationAudit.lean) check that adding an event preserves the historical locator, adding a menu listing leaves the other evidence unchanged and returning a PDF event date requires the requested type of event. No output column asserts commencement or current force.
