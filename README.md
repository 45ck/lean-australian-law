# Lean Australian Law

Commonwealth and New South Wales legislation, checked with Lean 4 and Python. This is an independent research project. It checks selected statements about recorded legislation and a small historical rule. It cannot establish the correct interpretation of a statute or decide a legal matter.

## What works

| Question | Result | Evidence |
| --- | --- | --- |
| Do the successful Commonwealth references in the upstream model point to the recorded provisions? | The independent Python reader checked 204,407 references across 5,302 structured titles. | [Full replay](corpus/replay.json) · [Method](corpus/README.md) |
| Do the two Commonwealth projects flag the same section pairs? | 105 shared pairs. Of these, 59 have one row per side and matching parsed designators. | [Counts](evidence/comparison.json) · [Exclusions](docs/method.md) |
| What does Lean recheck locally? | The indexed Constitution structure, the Acts Interpretation Act 1901 reference list of 64 entries, historical NSW references and a commencement rule. | [Proofs](LexAustralis.lean) · [Dependencies](evidence/axioms.json) |
| Can a NSW reference select a Commonwealth provision over a local provision with the same number? | The historical example resolves one federal reference and eleven local references. Removing the federal target gives an unknown result. | [Source spans and procedure](nsw/README.md) |
| Does the model reproduce a known commencement date? | For the original NSW s 81 and Schedule 1, it returns 1 September 1987. A replacement schedule is outside this rule. | [History and sources](nsw/HISTORY.md) · [Lean](LexAustralis/Commencement.lean) |

The Commonwealth replay checks the generated positive reference set. Its result says nothing about uncaptured references or omitted laws. The local Lean build covers a selected subset of the upstream data. NSW coverage is two passages of one Act and one historical rule.

## Start here

With Git, Python 3.11 or later, Make and Lean 4.35.0 available through Elan, run

```sh
git clone --recurse-submodules https://github.com/45ck/lean-australian-law.git
cd lean-australian-law
make verify
```

For an existing checkout run `git submodule update --init` first. The Python checks use the standard library. With the toolchain installed, `make test proofs` works without the submodules. The full comparison and replay require both pinned checkouts. The replay indexes all generated units in memory.

| Command | Purpose |
| --- | --- |
| `make test` | Run regression, boundary and mutation tests |
| `make proofs` | Compile the selected Lean modules, check axiom dependencies and compare Lean with Python on 61 rows |
| `make compare` | Verify pinned inputs and reproduce the comparison |
| `make replay` | Recompute the upstream reference check and compare its input hash and totals |
| `python3 nsw/commencement.py` | Show the historical rule output and its scope boundary |

## Upstream credit

* [chaitanyarahalkar’s australia-lean](https://github.com/chaitanyarahalkar/australia-lean/tree/82e5af1d5fd1c55c742222e23c77df9c91d45eeb) supplies the CC0 kernel, the generated Commonwealth data and one comparison export.
* [l0cka’s lean-aus-law](https://github.com/l0cka/lean-aus-law/tree/d203d72efe5a38d7e363e1699e230690b8cf1ee3) supplies a second Commonwealth audit for comparison. The source stays in its own repository.

[Attribution and rights](THIRD_PARTY.md) · [Source hashes](sources.lock.json) · [Verification record](evidence/README.md)

## Author

Built by [Calvin Kennedy](https://calvinkennedy.com/?utm_source=github&utm_medium=readme&utm_campaign=lean-australian-law), an independent software developer in Newcastle, Australia. I help people finish and ship software they've already started, including apps built with AI tools.
