# Coverage and evidence

This chapter records the public project's coverage on **14 December 2026, Australia/Sydney**. The project works with captured legislative texts, source observations and selected executable interpretations. Full source files and generated text modules remain in local caches; the repository supplies code, derived observations and verification receipts. Its checks establish properties of those inputs and models. **Complete current legislation, complete legal meaning and independent professional validation remain open.**

The [verification record](../evidence/README.md) and [run manifest](../evidence/continuation.json) identify the tested implementation. Component receipts below retain source identities, hashes, counts and limitations. A new capture can change the result; a dated receipt is not a live service.

## What each count means

| Term | What is counted | What the count does not establish |
| --- | --- | --- |
| Inventory record or candidate key | An entry returned by a named source or derived from a stated identifier rule | A distinct enactment, an available text or current legal force |
| Historical text definition | One selected extracted edition stored as a Lean `Document` | Accurate extraction of every table, note or image; executable legal meaning |
| Current XHTML definition | One spine part of a selected EPUB, with edition and document selectors | A separate Act for each part; agreement with an authorised PDF |
| Binary asset | One image member and its exact source relation, stored as a typed value | An interpreted formula, map or diagram |
| Executable rule | An explicit translation of selected wording and supplied premises | A general legal-language parser or a finding about a person's circumstances |
| Proof or comparison | A theorem about a model, or agreement on specified test inputs | An independent check that the model expresses the law correctly |
| Review vote | An identified reviewer's assessment of the legal interpretation | Another automated run, an AI cross-check or a published account of the underlying case |

These measures overlap. A title can have several editions; an edition can have several text parts and images. The same rule can generate many test rows. Adding those quantities does not give a number of laws proved.

## Legislative sources

### Historical text archive

The [archive](../whole/README.md) contains the following selected extracts from the pinned OALC mirror. Primary and secondary are the source's classes.

| Jurisdiction | Primary records | Secondary records | Total records | UTF-8 body bytes |
| --- | ---: | ---: | ---: | ---: |
| Commonwealth | 4,661 | 27,482 | 32,143 | 733,772,426 |
| New South Wales | 1,418 | 798 | 2,216 | 217,277,926 |
| Total | 6,079 | 28,280 | 34,359 | 951,050,352 |

All definitions passed the individual kernel check. All **245 generated modules** also compiled, and importing their stored values reproduced **952,865,372 framed bytes**, including the identity and length fields. The [archive receipt](../whole/books.json), [module manifest](../whole/modules.json) and [object receipt](../whole/objects.json) bind these results. Body bytes and framed bytes measure different representations.

This selection excludes 213 Norfolk Island records, judicial decisions and other jurisdictions. It is a historical collection, not a statewide or national in-force inventory. Source extraction can lose formatting and content. The [mirror reconciliation](../inventory/FULL.md) explains the source relationship and its limits.

A [separate supplement](../whole/SUPPLEMENT.md) stores **124 NSW source records**: 76 bill records, 41 Admission Board PDF links and seven Gazette issues. Its source types distinguish bills and other material from enacted legislation. The [supplement receipt](../whole/supplement.json) records 123 unique PDF digests; shared files do not become separate source documents merely because they have more than one record. The [bill scan](../register/OPERATIONS.md) identifies drafting cues for reading, not completed amendments.

### Commonwealth current-version observation

The [current census](../current/README.md) returned **51,712 distinct records across 104 pages** for `isCurrent eq true and status eq 'InForce'`. The observed flags, reported total and identifier ordering passed the recorded checks. The result includes Gazette and other Register material. It is not a count of substantive laws.

Every positive title ID from the earlier three-list observation has a current-version row. The [census receipt](../current/census.json) records this comparison:

| Earlier title list | Current register ID present in archive | Current register ID absent | Current version has no register ID | Total |
| --- | ---: | ---: | ---: | ---: |
| Acts | 4,206 | 447 | 146 | 4,799 |
| Legislative instruments | 21,748 | 2,291 | 128 | 24,167 |
| Notifiable instruments | 2,159 | 1,440 | 6 | 3,605 |
| Total | 28,113 | 4,178 | 280 | 32,571 |

**Register-ID presence establishes identifier presence only.** A rectification can retain that ID. The historical file's rectification and equality with the current file remain unverified. The query reports this boundary explicitly. A current version without a register ID cannot be replaced by its latest registered predecessor.

The earlier [title-list reconciliation](../events/README.md) had a reported total of 32,579. Seven rows were not returned and one returned row carried a negative status flag. Five additional title-level matches based on headings raised its archive matches to 29,447, but did not verify the missing edition links. These are title-level observations, distinct from the current identifier comparison above.

A [later Title lookup](../current/additions.json) confirmed three additional Acts and five legislative instruments outside those lists. It does not explain the earlier eight-row shortfall: the endpoints and observation windows differ. The National Health Act's current compilation adds one missing registered Act version to the capture selection. The other two Act version IDs already occur in the archive.

Across the full census, the [pending ledger](../current/pending.json) pairs **281 unregistered current records** with their latest registered predecessors. It records **323 amendment reasons from 191 amending titles**. Every pair states `current_text_available: false` and `amendment_application: not_reconstructed`. Amendment dependencies have been recorded; their complete textual and legal effects have not been reconstructed.

The HTTP observations span several minutes and have no atomic snapshot token. Their hashes detect changed captured bytes. They do not authenticate the publisher, prove that the list remained unchanged between requests or establish a provision's legal operation.

### Captured current Act editions

After the supplemental lookup, the [capture](../current/capture.json) selects **448 registered current Act version IDs absent from the historical archive**: 185 Acts outside the earlier title selection and 263 updated editions of represented Acts. The capture contains one EPUB per selected edition.

| Representation of the selected EPUBs | Definitions or assets | Lean modules | Verified readback |
| --- | ---: | ---: | --- |
| XHTML spine parts | 504 | 200 | 372,300,302 framed bytes; [text receipt](../current/packed.json) |
| Image members | 1,788 | 12 | 16,970,894 decoded bytes; [asset receipt](../current_assets/proof.json) |

The text reader follows the spine and rejects missing assets, duplicate references, unlisted HTML, invalid UTF-8 and escaping paths. It retains the XHTML bytes, including tables, attributes and alternative text. The [asset importer](../current_assets/README.md) uses `BinaryAssets.Asset`, separate from `Document`. Its source relation includes the title, registered edition, document number, volume, rectification and member path. Python independently decodes the values read from compiled Lean modules and compares every byte with the original image member.

These counts describe two representations of the same captured EPUBs. They do not add independent Acts. The checks preserve captured text and image bytes; they do not prove EPUB–PDF agreement, rendering, image interpretation or the legal meaning of the provisions. The download uses the greatest **observed** rectification number for each selected document and volume, not a perpetual assertion of latest status.

### NSW discovery and statewide coverage

The combined discovery index contains **12,834 candidate instrument keys across years and publication stages**. The [all-years Parliament listing](../nsw_current/README.md) supplies 12,275 bill records; a bill record is not itself a verified legislation-site key. The [tabling collection](../statewide/README.md) contains 1,047 records and 733 distinct statutory-instrument keys. Its ten attached unproclaimed reports contain 834 entries for 100 titles, while one further report has no attachment. Absence from a report is distinct from an unavailable report.

The December inventory comparison retrieves both lists at their stated **12 December 2026** data date. The [receipt](../nsw_inventory/receipt.json) and [catalogue](../nsw_inventory/catalogue.tsv) preserve exact memberships:

| Family | NSW Legislation Twin | External departmental list | Both | Twin only | External only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Acts | 904 | 882 | 861 | 43 | 21 |
| Statutory instruments | 793 | 562 | 550 | 243 | 12 |
| Environmental planning instruments | 195 | 191 | 189 | 6 | 2 |
| Total | 1,892 | 1,635 | 1,600 | 292 | 35 |

The union has **1,927 IDs**, with **327 membership differences**. The net count difference is 257. All external-only IDs have [source findings](../nsw_inventory/evidence.json). Twenty-one are private Acts already in the historical archive, outside the Twin's stated public-Act collection. Thirteen further candidates enlarge the earlier discovery union; the remaining instrument was already in the parliamentary ledger.

The findings include Twin entries for Acts which official agencies report as repealed, an external-list entry marked spent, and an EPI ID that represents a view of standard provisions prescribed by another ID. These counterexamples prevent a list membership from being used as current legal status. Every lookup returns `legal_status: unassessed`.

The four authoritative NSW in-force tables—public Acts, private Acts, statutory instruments and environmental planning instruments—returned HTTP 403. No authoritative complete statewide table was obtained. The [inventory chapter](../nsw_inventory/README.md) records the attempts, source scope and accessible primary findings. The external Cut The Red Tape list supplies discovery evidence; NSW legislation remains the authoritative source.

### The missing PDF compilation dates

The [date investigation](../dates/README.md) recovered identifiable historical events for all **70** PDF records with a null document date: three assents, 59 website publications, seven Gazette publications and one publication deemed for a limited statutory purpose. Their common dated locator is the collection day, 10 March 2025. It cannot identify the compiled text's edition.

The [edition investigation](../editions/README.md) found **71 published edition dates covering 50 identifiers**. None establishes the date of the exact text captured for any record in this cohort. All compilation-date fields remain unknown. The [duration example](../provenance/README.md) demonstrates why a later collection date cannot establish continuing force.

## Executable rules and their boundaries

### Commencement candidates

The extractor recognised **5,341 candidate expressions** in the historical archive. The refreshed [event outcomes](../events/outcomes.json) supply **5,041 conditional candidate dates before provision selection**:

| Outcome with the recorded evidence and no caller facts | Records |
| --- | ---: |
| Express fixed date | 1,786 |
| Date calculated from a linked event | 3,255 |
| Requires a portion and evidence for that portion | 298 |
| No safe appointment binding | 1 |
| Conflicting assent evidence | 1 |
| No supported expression | 29,018 |

This is the refreshed result. The earlier start-model benchmark supplied 5,031 dates before the additional original notices were bound. The [event chapter](../events/README.md) explains the increase; the [scan receipt](../starts/coverage.json) retains the extraction classifications.

Linked inputs include **2,020 Commonwealth registration dates**, all **78 extracted NSW assent triggers** and **159 NSW publication triggers**. Making/assent observations cover 965 Commonwealth Acts and five instruments. The [source joins](../events/README.md#which-event-did-the-rule-ask-for) retain exact editions and event kinds. Metadata-only readings, conflicting dates and weaker title-and-year matches remain visible.

The [original notices](../appointments/README.md) add eleven located appointments, of which ten can bind. Wagga Wagga's observed Gazette publication follows the appointed day, so its commencement remains withheld. The Quorum Act's printed assent conflicts with the Register and Gazette observations, so its next-day result also remains withheld. Neither conflict is settled by counting repeated source reports as independent votes.

The default rules require positive evidence of applicability and absence of an express provision. Failure to recognise wording never activates a default. A supplied appointment day must already have the appropriate legal scope and effect. A candidate date alone does not establish continuing force, application, validity or a person's rights.

### Original provision selection

The [provision package](../provisions/README.md) supplies **175 profiles and 266 rules from 176 official history passages**, with two direct proclamations as corroboration. It covers 161 complete original source partitions and 14 partial partitions. One further record delegates to the existing Coal model. Of the portion-dependent records, **122 have no executable handler**: 62 sources remain unresolved, 58 have only cross-reference evidence and two captured histories have not been translated. The [attempt ledger](../provisions/attempts.json) preserves every research attempt.

“Complete original partition” describes the translated source's scope. It assumes that the requested unit existed in the original enactment and has the supplied membership. The caller must establish both facts. The selector does not infer a section's Part from its number. Later inserted or substituted text requires its own amending origin. A Part heading is not a body provision, and a literal Division label cannot be replaced with an invented composite label.

Missing membership, an unsupported domain, a blocked original unit, conflicting dates or an unestablished original origin withhold the result. A returned date says that the original commencement date follows under those inputs. It does not say that the unit still operates or applies to the case.

The [receipt](../provisions/evidence.json) records **103,031 Lean–Python comparisons, 96 source fixtures and 17 audited proofs**. All 110 automatically classified single-date histories have captured Original legislation → Amending legislation boundaries. Four [baseline defect regressions](https://github.com/45ck/lean-australian-law/blob/2441fe5ad8ee42680cffeb9447155585e09f0dbf/provisions/regression.json) check an express exception, heading scope, literal Division labels and a truncated history. Each faulty implementation failed its named test and the corrected version passed the same test. The documentation release adds a [fresh-checkout regression](../provisions/README.md#verification-and-defect-evidence) for the Coal adapter and isolated provision execution; the source selection and legal models remain unchanged.

### Selected amendments, savings and temporal rules

| Model or reconstruction | Covered result | Evidence and limit |
| --- | --- | --- |
| Commonwealth Acts Interpretation Act s 15AA | Three textual changes reproduced against separate official endpoints | [Amendment replay](../amendments/README.md). Equality is for the stated normalised representation; application and savings remain separate. |
| NSW Admission Board Rules | 512 unit observations across five editions. Of 31 edit comparisons, 24 matched, two differ in spacing or punctuation and five require review. | [Chronology and source pins](../chronology/README.md). Intermediate amendment completeness is not established. |
| NSW tenancy amendment | All 24 Schedule 1 item dates; selected rent, notice and agreement savings. 10,160 comparisons and ten proofs. | [Tenancy model](../savings/README.md). Observation cutoff is 30 September 2025; factual and statutory applicability are caller premises. |
| Start and repeal boundaries | 181 candidate repeal sentences; 102 have both a candidate start and an explicit repeal boundary. 3,054 comparisons and six proofs. | [Repeal model](../repeals/README.md). Bare “on” is withheld; scope, later changes and surviving rights need separate assessment. |
| Duration and revocation | 10,080 answers and five proofs for the conditional original period | [Duration model](../provenance/README.md). An unknown revocation is not treated as no revocation. |
| Coal retrospective validation | 13,292 comparisons and ten proofs, separating event, review and knowledge dates | [Coal model](../retrospective/README.md). Identified proclamation, otherwise-effective act, legislative-power and NSW clause-applicability premises remain explicit. |
| Admission Board interim membership | 2,187 assignments across six output fields and five proofs | [Interim model](../chronology/README.md#interim-membership). It does not decide actual nominations or other grounds for leaving office. |
| Parliamentary signals | 2,247 outputs and four proofs | [Signal model](../statewide/README.md). A chamber label or report heading is retained as a dated observation. |

The Board source comparison finds the Gazette's rule 67 paragraph label `(4)` absent from later consolidations. It also records **$1,230** for subject enrolment in the July 2025 Gazette and **$1,089** in the January 2026 consolidation. Those source differences do not establish the amount legally payable or their legal consequences. Publication, later amendments, tabling and disallowance require separate assessment.

The Coal regression is a warning about shared model error. The earlier Lean and Python versions agreed while both conflated an earlier event day with the later review day. The [recorded regression](../retrospective/regression.json) shows the earlier implementation failing the past-act test and the corrected implementation passing it. Independent code paths alone cannot validate a shared legal premise.

## Earlier benchmarks retained from the project introduction

These are bounded benchmarks. They remain useful evidence, but do not expand the source selection or measure accuracy on unseen legal questions.

| Question | Recorded result | Evidence and scope |
| --- | --- | --- |
| Do the shared NSW extracts agree? | All 1,855 texts available from both sources matched exactly. Another 361 records have mirror evidence only. | [Full source comparison](../inventory/FULL.md) · [Publisher sample](../inventory/README.md). Shared upstream origin can preserve shared errors. |
| Can effective time and knowledge time be separated? | 16 recorded events across three Acts; 9,009 date comparisons | [History model](../research/README.md) · [Event ledger](../research/changes.json). These are selected event histories, not complete amendment histories. |
| How much constitutional case material is encoded? | Eight annotated issues from six High Court judgments; nine judgments and 11 citations in the graph | [Issue model](../authority/README.md) · [Graph](../authority/graph.json). Three judgments supply citation context only. |
| Does the expression compiler preserve its defined meaning? | A Lean theorem covers the defined language; Python and the Lean machine agree on 1,024 evidence combinations | [Compiler](../LexAustralis/Reasoning.lean) · [Research receipt](../research/evidence.json). A mistranslated rule can still compile correctly. |
| Do generated positive Commonwealth references point to recorded provisions? | 204,407 independent Python checks across 5,302 structured titles | [Replay](../corpus/replay.json) · [Reader](../corpus/README.md). This checks the supplied positive reference set, not omitted laws or uncaptured references. |
| Do the two Commonwealth projects identify the same section pairs? | 105 shared pairs; 59 have one row per side and matching parsed designators | [Comparison](../evidence/comparison.json) · [Method and exclusions](method.md). Editions and source representations can differ. |
| What did the initial local Lean reference check cover? | Indexed Constitution structure, a 64-entry Acts Interpretation Act reference list, historical NSW references and one commencement rule | [Selected imports](../LexAustralis.lean) · [Axiom audit](../evidence/axioms.json). This is a subset of the upstream corpus. |
| Can a NSW citation choose the federal provision with the same number? | One federal and eleven local references resolve; removing the federal target gives unknown | [Historical NSW example](../nsw/README.md). The source version fixes the scope. |
| Can the initial commencement example reproduce the recorded day? | 1 September 1987 for the original NSW s 81 and Schedule 1 | [Sources and assumptions](../nsw/HISTORY.md) · [Lean rule](../LexAustralis/Commencement.lean). A later replacement schedule is outside that rule. |

The initial proof driver compared **61 outputs**. The research driver added **10,033 outputs** and audited **15 further declarations** beyond the original twelve. Their combined 10,094 rows are implementation comparisons, including the histories and evidence combinations above. Later packages have separate receipts; these measures should not be summed as legal coverage.

## Constitutional interpretation and independent review

The issue annotations distinguish four findings of inconsistency, two unsuccessful arguments and two questions not reached. The [evaluator](../authority/README.md#how-to-interpret-a-replay) checks all 243 three-valued premise combinations against a completion oracle. It retains uncertainty when different completions change the result.

The issue labels and legal premises came from the same readings of the judgments. Their agreement measures internal consistency. A citation edge does not establish approval, binding force or later treatment. The model does not reconstruct every statute for the judgment date, infer legal premises from new facts or predict a dispute's result.

**Independent professional reviews of these models: zero**, as recorded in the [release manifest](../evidence/continuation.json). Automated checks, technical peer review and published discussion of a case do not count as reviewer votes on the implementation. The project has no independent legal accuracy estimate or complete later-treatment review.

## Verification scope and reproduction

The integrated result published in **baseline [2441fe5](https://github.com/45ck/lean-australian-law/commit/2441fe5ad8ee42680cffeb9447155585e09f0dbf)** passed **304 distinct top-level Python tests across 13 suite invocations**, Lean builds, axiom audits and the recorded model comparisons on 14 December 2026. The run used Linux x86-64, Python 3.12.16 and Lean 4.35.0. The [baseline output](https://github.com/45ck/lean-australian-law/blob/2441fe5ad8ee42680cffeb9447155585e09f0dbf/evidence/verify-2026-12-14.txt) and [baseline manifest](https://github.com/45ck/lean-australian-law/blob/2441fe5ad8ee42680cffeb9447155585e09f0dbf/evidence/continuation.json) identify the checks and their hashes. This earlier total does not count the added fresh-checkout test or documentation checks; see the [verification record](../evidence/README.md) for later runs. Isolated defect runs and repeated green controls are separate from the test total.

The baseline archive-rule replay also passed. Its [recorded output](https://github.com/45ck/lean-australian-law/blob/2441fe5ad8ee42680cffeb9447155585e09f0dbf/evidence/archive-rules-2026-12-14.txt) covers the historical scans, selected Gazette and edition comparisons, notice joins and provision source checks. Current text and image compilation have their own complete readback receipts above. Ordinary verification does not silently repeat every large source download or full object build.

| Command from the repository root | Evidence reproduced | Required inputs |
| --- | --- | --- |
| `make verify` | Ordinary tests, pinned upstream comparison and replay, Lean builds, model comparisons and receipt checks | Pinned toolchain, Python, Make and both submodules |
| `make proofs` | Selected Lean modules, axiom dependencies and the initial output comparison | Pinned toolchain and Python |
| `make research` | Inventory, authority and temporal tests; added proof audit and comparisons | Pinned toolchain and Python |
| `make continuation` | Current metadata, capture receipts, inventory differences, notices and original selectors | Committed evidence and pinned toolchain |
| `make current-sources` | Exact captured Commonwealth response and EPUB replay | Original current-source cache |
| `make current-objects` | Compile and read back all selected current text and image values | Original current-source cache and adequate memory/disk |
| `make rebuild-objects BOOKS=local/books` | Generate, compile and import the complete historical selection | Prepared historical archive |
| `make archive-rules BOOKS=local/books` | Re-extract historical rule spans and recheck specified primary sources | Historical archive and the component source caches |
| `make inventory-replay` | Recheck 19 cached publisher pages and the shared NSW identifiers | Original publisher response cache |

The [source manifest](../sources.lock.json) and [third-party notices](../THIRD_PARTY.md) explain the pinned inputs and reuse terms. Axiom audits cover named declarations and their dependencies; they are not audits of every theorem in the upstream projects. A passing mutation test shows that the named defect was detected. It does not show that every possible defect or interpretation error has been excluded.

## Remaining work

| Area | What remains unverified or incomplete |
| --- | --- |
| Whole-law coverage | Other Australian jurisdictions, omitted sources, judgments and substantive legal rules remain outside this selection. Stored words are not executable obligations. |
| Current NSW coverage | Authoritative dated statewide tables and complete current text acquisition remain unavailable. Mixed historical and discovery keys cannot supply that denominator. |
| Current Commonwealth coverage | Missing instrument editions remain outside the Act capture. Existing archive ID matches still need rectification and text comparison. Pending current versions need amendment reconstruction. |
| PDF provenance | The exact captured compilation dates in the undated cohort remain unknown. Event dates and later editions cannot fill those fields. |
| Commencement and original units | Unsupported wording, partial or absent profiles, unresolved source conflicts and missing original-unit evidence still withhold results. Later inserted and substituted provisions need separate origins. |
| Amendment and transition reconstruction | The implemented examples do not cover every amendment, application provision, saving, revival, disallowance or surviving right. Board text and fee discrepancies still require legal assessment. |
| Source equivalence | Historical extraction accuracy, captured EPUB agreement with authorised PDFs, image interpretation and complete intermediate editions are not established by byte preservation. |
| Judicial and constitutional reasoning | Broader precedent, separate opinions, later treatment, complete historical statutes and application to new facts remain outside the issue sample. |
| Independent legal validation | Qualified reviewers still need to assess the source readings, encoded premises, scope and outputs. Software verification cannot supply those assessments. |

The repository makes missing evidence and unsupported scope visible in the query results. Further work must retain those boundaries while adding sources and executable rules.
