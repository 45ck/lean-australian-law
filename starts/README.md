# When does a commencement expression supply a date?

The [extractor](extract.py) recognised **5,341 candidate expressions** in 34,359 historical records. With the [linked events](../events/README.md), Lean returns a candidate day for 5,041. These are dates under an interpretation of selected words. They cannot establish whether a law governed a particular person or remains in force.

The refreshed [event ledger](../events/outcomes.json) includes ten new bindings from [original notices](../appointments/README.md). These totals precede the separate [original-provision selectors](../provisions/README.md).

## Run a historical query

```sh
lake build LexAustralis.Start LexAustralis.Catalogue
python3 -m starts.run --id federal_register_of_legislation:F2019L01021
python3 -m starts.run --id federal_register_of_legislation:C2004A03790
python3 -m starts.run --id nsw_legislation:2021-07-01/act-2011-035 --portion 8 --event appointment=2024-02-29
```

The first example adds one day to registration. The second returns null because the published dates differ. The third uses a **hypothetical** appointment day. A portion number here is a caller-assigned key that must identify the same portion on both sides. It does not identify a section by parsing its legal name. For a proclamation, supply the established operative day after any applicable adjustments. The model cannot authenticate caller inputs. A different day for the same event makes the result unknown. Keep caller evidence separate from the archived observations.

## Coverage and source interpretation

| Result with no extra input | Records |
| --- | ---: |
| Express fixed day | 1,786 |
| Day calculated from a linked event | 3,255 |
| Needs a portion and evidence for that portion | 298 |
| No safe appointment binding | 1 |
| Conflicting assent dates | 1 |
| No supported expression | 29,018 |

The [scan receipt](coverage.json) separates unsupported wording, ambiguous headings, unbounded sections and no body recognised. Each program row stores the catalogue ordinal, extraction method, rule, fixed day, character start, exclusive character end, extracted assent and informational table day. Ordinal days begin at 1 on 1 January 1. Zero in a stored day field means absent. Character offsets in the unmodified text start at zero. The program retains a publication duty mentioned alongside a fixed date. It does not decide the consequences of a failure to publish.

[Lean](../LexAustralis/Start.lean) considers a relative event only for the same edition, trigger and scope. A date in an informational column cannot supply an event. All 316 available checks of the informational column against extracted assent arithmetic agreed. See the [comparison program](run.py) and [proof dependencies](evidence.json).

The separate default rules require positive evidence of applicability and absence of an express provision. Failure to recognise words never activates a default. The conditional models use [Acts Interpretation Act 1901 (Cth) s 3A](https://www.legislation.gov.au/C1901A00002/2024-12-11/2024-12-11/text/1/pdf#page=22), [Legislation Act 2003 (Cth) s 12](https://www.legislation.gov.au/C2004A01224/latest/text) and [Interpretation Act 1987 (NSW) s 23](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-05-25/act-1987-015#page=16). A caller must check the relevant historical version, any exclusion or override and the validity of the base date. The instrument model concerns the ordinary day-after-registration expression. It does not decide the retrospective operation of a particular instrument.

Under the NSW default reading the search for a proclamation must be complete. A purported date outside the assent to day 28 window gives no result. For an otherwise valid appointment inside it, late publication moves the day to publication or the ordinary default day, whichever is earlier. The separate express-power function requires the published and appointed days and takes the later one. Its result has no day 28 cap. This distinguishes the two branches of s 23(5). No date comparison determines whether the appointment was authorised.

## Check the programs

```sh
python3 -m starts.run
python3 -m events.bindings
python3 -m unittest starts.test_start starts.test_regression -v
python3 -m starts.extract local/books
```

The first command checks 66,703 archive scenarios, 756 default cases, 105 express-power inputs and 13 theorem dependencies. The second evaluates all 34,359 rows with the recorded sources. The last needs the [local source archive](../whole/README.md). It regenerates the four text files and checks the digest for each edition's classification, record identity and accepted span. A passing test cannot detect every extraction or interpretation error.
