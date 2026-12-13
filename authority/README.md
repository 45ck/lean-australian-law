# Which section 109 question did the Court decide?

The High Court gave different answers to different questions in *Duncan*. The separate copyright questions in *NuCoal* and *Cascade* did not need a decision on those facts. A system that reports both as unsuccessful arguments on their merits would misstate the reasons at [52]–[55]. The [judgment](https://www.hcourt.gov.au/sites/default/files/eresources/2015/HCA/13.pdf#page=32) is the negative control.

## Run from the repository root

```sh
python3 -m authority.benchmark --check
python3 -m authority.benchmark --issue worthing-1988
python3 -m authority.benchmark --issue worthing-1993
python3 -m authority.benchmark --trace masson
python3 -m authority.benchmark --trace masson --kind principle
python3 -m authority.benchmark --issue masson-parentage --as-of 2019-06-18
python3 -m authority.control
python3 -m unittest discover -s authority -v
```

The date limits which judgments the replay can see. It does not reconstruct the statutes in force that day. The graph is a sample. Missing paths say nothing about the rest of the case law.

## Evidence and scope

[Graph](graph.json) records the court, neutral citation, decision date, official judgment PDF, selected passages and 11 references. Pages count PDF pages from one. Each edge points from a citing decision to the earlier authority or a same-day companion. A citation to explain corporate history or describe a submission does not show judicial approval. The path search returns one shortest path to each reachable case. Inspect the edge list for parallel references and individual opinions.

[Issue annotations](issues.json) capture eight historical questions from six judgments involving NSW and Commonwealth law. Three further High Court judgments provide citation context only. The sample follows the [Commonwealth Constitution, s 109](https://www.legislation.gov.au/C2004Q00685/asmade/1900-01-01/text/1/pdf#page=19) and the approaches described in [Worthing at [28]](https://www.hcourt.gov.au/sites/default/files/eresources/2025-10-28/HCA/Telstra%20Corporation%20Limited%20v%20Worthing%20%28S68-1998%29%20%5B1999%5D%20HCA%2012.pdf#page=21). Any effect is limited to the relevant inconsistency. Nothing in this sample establishes repeal or current applicability.

| Historical question | Encoded result | Basis |
| --- | --- | --- |
| Worthing, 1988 | Inconsistent | Exclusive federal treatment of the Commission, [23]–[25] |
| Worthing, 1993 | Inconsistent | State compensation would interfere with the federal scheme, [26]–[32] |
| Bayside, NSW cable charges | Inconsistent | The carriers had protection against discriminatory charges, [39]–[49] |
| APLA, advertising | Not established | Order 1(f)(C). Gummow J [211] and Kirby J [299] record the limit on the argument |
| Hamilton, NSW charges | Not established | Federal status came later, [2]–[7] and companion reasons [23]–[25] |
| NuCoal, copyright | Not reached | The facts did not establish ownership, [52]–[53] |
| Cascade, copyright | Not reached | The facts did not show actual or threatened infringement, [54]–[55] |
| Masson, parentage | Inconsistent | The Division covered the relevant subject, [51]–[52] |

## How to interpret a replay

Each input is a manual interpretation of the historical record. The five premises describe whether the question required a decision, whether the federal rule applied to the alleged conflict, whether state operation interfered with it, whether federal treatment was exhaustive and whether the state provision operated within that field. A direct conflict can suffice on its own. The field argument requires both exclusivity and overlap. For APLA the replay disables the unpleaded field route. The source fields stay unknown.

The evaluator returns `unknown` if different completions of the missing inputs change the result. The check compares a short-circuit implementation with enumeration of every completion on all 243 three-valued rows. A sensitivity list identifies individual recorded premises whose removal changes the result. It does not identify every joint cause. The mutation control collapses `not_reached` into `not_established` in memory, checks that the named regression rejects the defect, then restores the evaluator and reruns the test.

[Outcome labels](outcomes.json) are stored separately from the inputs. Both came from the same readings of the reasons. Agreement measures internal consistency. There is no independent legal review, held-out prediction, later-treatment check or source PDF checksum. Official links and pinpoints permit review. The software neither derives legal premises from facts nor determines outcomes for new disputes.
