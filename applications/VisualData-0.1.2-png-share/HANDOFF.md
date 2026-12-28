# Desktop candidate handoff · #53

Use the [owner checklist](OWNER-ACCEPTANCE.md) and the integration PR for exact run
links, archive hashes and outstanding tests. The older #73 results in the
[integration map](INTEGRATION-MAP.md) are historical.

The candidate starts from main at 71940589dad9eb58b82ce35c24534aff9ed3f761.
The #28 base at 7b6b65d supplies the product foundation. Starting at c39f290
retains the keyboard code shared by #40 and #41. The Windows workflow restores
the #40 log checks, all five keyboard assertions and the 18-assertion scene
check alongside the #73 release export tests. Both export presets now list
multiple scripts, so each include list is checked by entry.

All desktop runtime, decoder and test inputs come from fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e.
The owner kit comes from 8ff15eede0af9cb5aace3f7a9adc0fcc0b246f28.
The replay ledger, artifact pins, independent package checks and measured
results belong to the separate QA branch. Keeping these outside the build
input lets the evidence refer to an immutable source commit.

The interchange audit emits uniquely named copies of the **tested** archives
only after the audit succeeds. Compare their SHA-256 values with the report.
Test the full folder offline, send the original PNG as a file, and use a new
output path for recovery. Linux users should save the PNG for sharing.
Physical transfer, clean-machine startup, visual layout and display scaling
require owner sign-off. This candidate does not authorize a release.
