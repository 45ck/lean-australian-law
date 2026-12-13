# What the comparison measures

**Question.** If each upstream flags a reference, does it identify the same source and destination? The input sets have different policies and versions. This experiment measures overlap. It cannot measure precision or establish legal error.

1. Fetch the two immutable revisions in [the source lock](../sources.lock.json). Verify the Git revision and SHA-256 digests before comparison. Reject duplicate IDs.
2. Start with the 12,654 rows in the left proved file. Keep operative cross-references with Act series and section addresses at both ends. This yields 1,387 rows. For the right file, start with the 404 reference rows. Keep the proved basis and Act sections with no schedule at either end. This yields 156 rows. The files do not have equivalent context labels.
3. Group by the four values source series, source section, target series and target section. Never join across Acts by section number alone. Retain multiplicity. Of 1,007 left and 140 right groups, 105 occur on both sides. The other 902 left groups and 35 right groups could reflect scope or parsing decisions.
4. Compare subdivision labels for the 90 shared groups with one row on either side. The left reader recognises typed subsection, paragraph and subparagraph paths. The right reader keeps alphanumeric components. The comparison is case-sensitive and drops the left type tags. Unsupported definitions and paths stay unresolved.

| Exclusive result for the 105 shared groups | Count |
| --- | ---: |
| Same parsed designators | 59 |
| Different parsed designators | 12 |
| Unsupported path | 19 |
| More than one record on at least one side | 15 |

The left file records the snapshot as 9 December 2026. The right export uses moving links. A shared section key therefore cannot establish that two records describe the same legal version. The separate [corpus replay](../corpus/README.md) handles positive reference lists. Never add its denominator to these candidate counts.

## Failure controls

`python3 mutations.py` edits temporary copies. It selects the earlier date, reuses a replaced schedule number, falls back to a local target, admits a transitional record, and ignores a repealed subdivision. Each named test must produce an assertion failure on the modified version, then pass on the original. A missing test or an import error fails the harness.

`python3 crosscheck.py` compares the exact order and identity of twelve historical references and 49 date pairs. Each date input is either unknown or one of the days immediately before, on and after each trigger. The Lean inventory and Python index are separate encodings of the same source sample. Their agreement is an implementation check, not independent legal review.
