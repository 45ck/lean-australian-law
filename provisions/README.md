# Original provision commencement

This package gives conditional original commencement dates for **175 of the 298** archive records that `starts` marked `portions`. It records **266 rules** from **176 official history passages**, with two direct proclamations as corroboration. The result depends on an identified original unit and its supplied membership in a Part, Division, section, Schedule or clause.

The package covers **161 complete original source partitions** and **14 partial partitions**. One further record, the Coal Industry Repeal Act 2001, delegates to the existing retrospective-validation model. **122 records have no executable handler here.** All 298 records have an individual research-attempt ledger. A complete original partition is a source scope map, conditional on the original unit and its supplied membership. Later inserted or substituted text needs its own amending origin. The package does not treat the original Act's date as the start date of every provision in a later compilation.

## Run

Use the repository's pinned Lean toolchain and Python 3, with no extra Python packages:

```sh
lake build LexAustralis.ProvisionsData
python3 -m provisions.check
python3 -m unittest provisions.test_check -v
python3 -m provisions.defect
```

If the verified legislation archive is available:

```sh
python3 -m provisions.check --books ../books
```

The original source captures are a local research cache. When that cache is present, `--captures` also rechecks each captured passage hash, date anchor and scope span. Default replay is offline. It checks the archived commencement ledger join, the pinned source manifest, the exact generated Lean program, execution results and proof dependencies. A hash of a captured source is an integrity check; it is not a fresh check of the official website.

## Query a real exception

The first Motor Accident Injuries Act 2017 proclamation excludes Schedule 4 clause 2. The remaining provisions commenced on 1 December 2017. These dates and scopes appear in the official history and the [first proclamation](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2017-497#page=1) and [remaining-provisions proclamation](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2017-638#page=1).

```sh
python3 -m provisions.check --id act-2017-010 --original \
  --field domain=schedule --field schedule=4 --field clause=2 \
  --as-of 2017-12-01
```

Result: candidate original commencement date `2017-12-01`; the supplied day has reached that date. Removing `--original`, omitting the clause, or using an unsupported Act returns an unknown result. `--original` asserts that the unit existed in the original enactment and that its identity is established. It does not make that fact true.

The day comparison says only whether the original commencement date has been reached. It does not say that the provision remains in force or applies to a person's case.

## Selector contract

`data.json` pins the source and profile pages by SHA-256. Those pages contain the explicit source-to-rule translation. `LexAustralis/ProvisionsData.lean` is generated from that manifest. The language supports exact field equality, conjunction, alternatives and an exclusion. The unqualified single-date parser accepts only a complete block between the Original legislation and Amending legislation headings. All 110 such blocks were captured with contiguous numbered source lines. An incomplete block, second stage or exception is rejected. Other scopes are translated explicitly; there is no unrestricted natural-language parser.

The fields are `domain`, `part`, `division`, `section`, `subsection`, `schedule`, `clause`, `subclause`, `item`, `extent`, `paragraph` and `chapter`. A supported query has domain `body` or `schedule`. Heading, missing-domain and other unsupported-domain queries are withheld. Published labels stay literal. For example, Motor Accident Injuries uses the published `division=2.3`, while Privacy Division 1 of Part 4 requires `--field part=4 --field division=1`. Schedule labels such as `6.10` and `4.9` remain literal. The model does not infer a section's Part from its number.

A missing field has two possible truth values. It is not treated as a negative answer. If any relevant rule remains uncertain, the evaluator withholds the date. A selected rule with no date also withholds the result. Two selected rules with different dates produce an unknown result. This can withhold a date for a broad Part query when the caller has not established membership needed to exclude another rule. A caller must supply enough original-unit evidence; the evaluator does not invent that evidence.

For Privacy and Personal Information Protection Act 1998 section 73, `extent` has two source-derived labels: `PrivacyCommitteeAct1975-ss4-13` and `PrivacyCommitteeAct1975-remainder`. The two repeal extents have different commencement dates. A section-only query therefore stays unknown.

## Substantive scope

| Original Act | Handling |
| --- | --- |
| Government Sector Employment 2013 | Schedule 6.10 on 16 September 2013; remaining original units on 24 February 2014 |
| Strata Schemes Management 2015 | Part 11, Schedule 1 clause 15 and Schedule 3 clause 16 on 1 January 2018; remainder on 30 November 2016; amended proclamation acknowledged |
| State Records 1998 | Part 4 on 1 July 1999; remainder on 1 January 1999 |
| Motor Accident Injuries 2017 | Part, Division, section and Schedule selectors split 8 September and 1 December 2017; express Schedule 4 clause 2 exclusion |
| Motor Accidents Compensation 1999 | Three dated stages; original section 61(6) is blocked because the official history records substitution before commencement |
| Privacy and Personal Information Protection 1998 | Four stages from February 1999 to July 2000, including subsection, sub-Schedule and repeal-extent selectors |
| Marine Safety 1998 | Only original sections 4, 126 and 137 on 1 July 2003; other units remain unsupported |
| Fuel Quality Standards Act 2000 (Commonwealth) | Original sections 1–11, 13–18, 21–29, 32–36 and 68–73 on 23 March 2001; remaining original units on 1 January 2002 |
| Other original Acts | 110 closed single-date histories and further staged histories; each source and selector is in the manifest |

The profile pages list every covered Act, archive edition, original commencement span, source and rule. Further staged profiles include Electricity Infrastructure Investment, Electricity Supply, Boarding Houses, Pesticides, Guardianship, Food, Native Title, Adoption, Workplace Injury Management and Workers Compensation, Retail Leases and Children and Young Persons (Care and Protection).

The State Records Part 4 date is an explicit inference: the source excludes Part 4 from the first date, then commences all uncommenced provisions on the second date. The program preserves that inference in the profile note. Other dates are the dates stated in the original-legislation histories; the package does not reconstruct every original Gazette separately.

## Verification and defect evidence

The checked receipt records **103,031** Lean–Python comparisons, **96** source-boundary fixtures and **17** audited Lean proofs. The Python oracle uses sets of admissible truth values. Lean uses a separate three-valued datatype. Deterministic cases cover individual literals, field pairs, missing membership, original-origin states and dates before, on and after commencement. Explicit fixtures test the material exceptions against expected source dates.

Five named defect regressions cover the express clause exception, heading scope, literal Division labels, source truncation and fresh-checkout execution. The first is `test_schedule4_clause2_exclusion`. Its isolated generated Lean mutation drops the exception and returns **8 September 2017** for clause 2. The test fails for that precise date mismatch. The unchanged program returns **1 December 2017** and passes the same test. `regression.json` records both outcomes and the program hash. The mutations never edit the checked source. Two regressions came from independent agent review: a Part heading must not enter a body provision's remainder branch, and published Division 1 must not miss a rule encoded with an invented composite label. A synthetic truncated-block counterexample checks that a hidden later stage cannot be excluded merely because the retrieved text stops early. This is technical peer review, not independent professional legal validation.

`test_fresh_checkout_without_cache_directory` runs the Coal adapter and an isolated provision program with no repository cache directory. Both paths failed on the original implementation because their temporary-directory parent did not exist. Both now use system temporary directories and pass. The fifth mutation restores that parent requirement and reproduces the failure. The complete unit suite has 14 tests.

The proofs establish original-origin gating, unknown and excluded membership handling, blocked original units, agreement of selected dates, conflict rejection and the day boundary. `returned_rule` proves that every returned date has a rule whose selector evaluates true and whose date is that result. Axiom auditing permits only Lean's standard `propext`, `Classical.choice` and `Quot.sound`; there is no `sorryAx` or added legal axiom.

## Retrospective Coal route

The existing `retrospective/Coal.lean` model handles the Coal Industry Repeal Act 2001 and the 2002 validation Act. The adapter reuses that source and its receipt. It requires a knowledge cut-off, an event day, identified-proclamation evidence and otherwise-effective evidence. A query before the 2002 validation evidence is available cannot receive the deemed 2002 commencement date through this route. Past-act validity remains subject to the separate Commonwealth and NSW power conditions.

```sh
python3 -m provisions.check --id C2004A00800 --original \
  --knowledge-as-of 2002-04-04 --as-of 2002-01-01 \
  --identified --otherwise-effective
```

This returns a conditional date through `Coal.validate`. It does not establish the validity of an arbitrary past act. The adapter and the existing retrospective replay are included in `provisions.check`.

## Research attempt ledger

`attempts.json` pins one row for each of the 298 portion records, including query text, primary URL attempts, response hashes and the resulting status. Of 122 direct history-URL retrievals, 120 returned access errors. A failed request is evidence of a retrieval limit, not proof that the source is absent. Captured source-reference reads can succeed even when a new request to the same URL fails.

## Evidence and limits

The NSW Parliamentary Counsel's legislation site supplies the primary history and proclamation sources. The source manifest stores URLs, the retrieval date, short quotations, full captured passage hashes, date-anchor offsets, scope-span hashes, the archive ordinal and the archived commencement sentence hash. Scope translation was done explicitly and is reviewable; it is not a claim that unrestricted legal language has been parsed or independently validated.

The model does not establish the existence of an arbitrary user-supplied provision, its membership in a Part, current legal force, later amendment origin, validity of a proclamation, savings, application to facts, implied repeal, judicial interpretation or professional legal approval. Fourteen Act profiles remain partial. The research ledger records 62 unresolved sources, 58 records with only cross-reference evidence, and two captured histories not translated. Search snippets and unqualified dates in another Act's amendment table were not promoted to whole-Act rules. The Coal handler retains its knowledge-time and power gates. These limits are executable where evidence is missing, and are stated in every query result.
