# Replay Commonwealth references

From the public repository root with the pinned submodule checked out, run

```sh
python3 -m unittest discover -s corpus -v
python3 corpus/replay.py upstream/australia-lean
```

The Python reader consumes generated data from [chaitanyarahalkar/australia-lean, commit 82e5af1](https://github.com/chaitanyarahalkar/australia-lean/tree/82e5af1d5fd1c55c742222e23c77df9c91d45eeb). Its reference predicate mirrors [AuLaw.Kernel.Basic](https://github.com/chaitanyarahalkar/australia-lean/blob/82e5af1d5fd1c55c742222e23c77df9c91d45eeb/AuLaw/Kernel/Basic.lean). No upstream program runs in this check.

For a source, the named unit must exist. If a position is present, the subdivision at that zero-based position must match the path. A missing position requires an empty path. The destination must meet those conditions, and its unit and any selected subdivision must both be in force. A duplicate path at a different position cannot establish that the selected subdivision is in force.

The checker reads the Constitution, Acts and legislative instruments. It checks the two root import lists against the modules on disk. It rejects unsupported encodings of section and reference rows. It checks 13 totals against the upstream summary. The report counts failed rows separately from invalid endpoints because both ends can fail.

The input digest commits to each relative POSIX path in UTF-8, a zero byte and the raw SHA-256 digest of its file. The order is the summary, Basic kernel, Structure and Refs roots, then all title indices and section files by module name, then all reference files by module name. The CLI returns 1 on a changed digest, count discrepancy or invalid reference, and 2 if it cannot parse the input.

## Limits

Only the reference lists labelled successful upstream enter this check. The checker does not interpret Lean programs, rebuild kernel proofs, validate every index property, audit excluded candidate references or extract the underlying statutes again. A pass means that the supplied positive references satisfy this independent implementation on the supplied structure. It says nothing about missing citations or current law.

## Counts

The generated structure includes active and inactive units. The [upstream summary generator](https://github.com/chaitanyarahalkar/australia-lean/blob/82e5af1d5fd1c55c742222e23c77df9c91d45eeb/tools/export_results.py#L134-L146) counts only live units and their subdivisions in each collection's units and provisions. It reports inactive units separately. The reader still indexes every unit to check inactive targets. The first full replay exposed a discrepancy in all six active count fields when the reader included inactive units. The regression `test_inactive_unit_excluded_from_live_summary` reproduced the cause with a two-unit fixture.

## Negative control

To test an inactive destination with duplicate paths, remove the final subdivision status check in `valid`. The test `test_repealed_target_at_exact_position` then fails because the destination is accepted. Restoring the check makes the test pass. The eight tests use synthetic records. One compares all 320 combinations of unit status, subdivision statuses, path, position and endpoint role in a bounded example with a separate set-based oracle.
