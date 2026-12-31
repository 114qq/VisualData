# #105 · Independent checks on the #133 M001 arithmetic helper

Pinned [#133 at 6df83ed](https://github.com/114qq/VisualData/commit/6df83edf8d4eea23760611f8de9f1f2640e47898). The recorded arithmetic and example values reproduced. The helper could still emit PASS for incorrect values. This patch changes the standalone checker and adds review tools. It leaves the draft, original evidence, Python reference, product and format unchanged.

## Reproduction and correction

The [ordinary](evidence/arithmetic-original-01.txt) and [optimized](evidence/arithmetic-original-O-01.txt) runs reproduced the committed Python 3.13.5 result on Windows 10 with Python 3.10.11 after accounting for the runtime field. A matching positive result alone did not establish whether the checker would detect incorrect values.

[Negative controls](test_checker.py) change one expression or constant at a time in a disposable copy. Each subprocess runs isolated with `-I -B`, with and without `-O`. The tests require a nonzero exit, no PASS output and a diagnostic identifying the failed check.

| Deliberately wrong value | Original ordinary | Original optimized | Fixed, both modes |
| --- | --- | --- | --- |
| Reference header ends in a970 in place of a97b | Rejected | False PASS | Rejected |
| Expected CRC 29B0 | Rejected, missing label | False PASS | Rejected |
| Subtract 33 bytes for maximum payload | False PASS | False PASS | Rejected |
| All permutation positions zero | Rejected, missing label | False PASS | Rejected |

The [original suite](evidence/tests-original-01.txt) had seven failed subtests, five false positives and two missing diagnostic labels. Python [may remove assert statements under optimization](https://docs.python.org/3.10/reference/simple_stmts.html#the-assert-statement). The original checker also printed computed capacities without comparing them to the spec. Explicit conditions now validate arithmetic, generator, CRC, header and permutation. The four computed rows must equal literal draft values including capacities and profile 3 multipliers before emitting PASS.

The [fixed suite](evidence/tests-fixed-01.txt) checked two positive and eight negative subprocesses. Both [ordinary](evidence/arithmetic-fixed-01.txt) and [optimized](evidence/arithmetic-fixed-O-01.txt) output still match the documented result except for the runtime version.

## Provenance

[Source review](source_review.py) matched the baseline Git tree and 12 blobs at `71940589dad9eb58b82ce35c24534aff9ed3f761` plus the four unchanged core blobs at [#116](https://github.com/114qq/VisualData/pull/116) head `33f3fb9a4d0101f2967e216c4135500b46ddba51`. The first [table comparison](evidence/source-review-01.txt) missed thousands separators in the profile 3 encoded-byte column. Corrected the review script's display formatting. [Second run](evidence/source-review-02.txt) matched all four capacity rows, four multiplier rows and three compact examples, including first parity and matrix digest.

## Repeat from the repository root

~~~sh
python -B specification/check_m001_arithmetic.py
python -B -O specification/check_m001_arithmetic.py
python -B qa/m001-checks-105/test_checker.py
python -B qa/m001-checks-105/source_review.py
~~~

The last command requires Git and the commits named in the source manifest, including the #116 head. The checker itself uses the Python standard library and literal draft values. The review parser targets the current Markdown table layout.

[Manifest](manifest.json) records the commands, exit codes and normalized artifacts. [Original capture hashes](evidence/origin.json) cover combined output with exit markers before masking local paths and normalizing line endings and trailing spaces.

## Handoff

The check covers the specified arithmetic and table examples. Full independent decoding, damaged matrix recovery and physical performance remain outside this test. Keep the specification in draft. Ask a reviewer to repeat the negative controls and review the draft decoder requirements separately before any owner decision on compatibility.
