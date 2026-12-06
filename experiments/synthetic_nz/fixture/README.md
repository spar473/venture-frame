Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This checks methods and pipelines. It says nothing about any real company, investor or fund.

# External fixture recipe
Build with --n 120 --out ~/synthetic-nz-out/fixture. One approved fixture folder of generated rows is committed: `v21/` (120 invented ventures, approved N2 exception below). It is the single exception; no other generated rows are committed. Tests use a temporary directory under ~/synthetic-nz-out.


## Approved N2 exception, 2026-12-06

The earlier recipe-only restriction above describes v1/v2. Kevin approved committing
at most 200 synthetic ventures. `v21/` contains 120 unique invented ventures in two
paired information panels, 18 public CSV tables and a labelled SHA-256 manifest.
No truth weights or real records are included. This is a structural test fixture;
its small cohort is not expected to pass the full-panel hazard power gate.

Regenerate externally with `build_v21 --n 120 --fixture --out
~/synthetic-nz-out/v2.1/fixture-source`, then run `exports_v21 --out` on that folder
with `--commit-fixture`. The sole repository output exception is this exact
fixture/v21 subtree, enforced by exports_v21.commit_fixture. The generic generated
output guard still refuses all checkouts. The regeneration test compares every byte
of all 18 CSVs and their digests without writing the committed fixture.
