<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — repository foundation
-->

# Validation

This checkout's repository foundation is under qualification. Another repository's tests or coverage do not qualify it.

**Not qualified here:**

- any registered record schema;
- any feedback policy, estimator or admission record;
- parity with SCPN Quantum Control.

## Maintained scope

The Python repository controls and their dedicated tests are enrolled in:

- Ruff linting and formatting;
- strict mypy;
- native NumPy-style documentation;
- statement and branch coverage.

**Coverage target:** full meaningful coverage of every maintained source file.

**Test surface:** each repository control exposes a public entry point tested on both success and refusal paths.

## Pair spacing

`scpn_qc_control.pair_spacing`, run as `scpn-qc-control pair-spacing screen`, screens the frequency spacing of declared coupled pairs against a guard.

**What its tests establish** (`tests/test_pair_spacing.py`, `tests/test_command.py`):

- for every pair of small integer intervals the minimum, the maximum and the disposition equal an independent exhaustive enumeration of both intervals;
- the disposition changes exactly at the guard: separation at least the guard is clear, a maximum below the guard is a certain conflict, anything between is a possible conflict, and the exit code follows;
- rows are sorted, edges are undirected, unlisted nodes are ignored and the most severe row decides the status;
- the mapping must name the exact design and policy bytes, and a stale digest is refused;
- the limits are exact at their bounds: 1 MiB per document, 2 to 4,096 nodes, 1 to 16,384 edges, frequencies and guards from 1 Hz to 2^53 − 1 Hz, with the interval of every transition kept inside that range;
- arithmetic stays in exact integers next to the 2^53 − 1 ceiling;
- duplicate keys, another profile or unit, malformed identifiers, self-loops, unknown nodes and repeated edges are each refused for their stated reason, as are a directory, a named pipe and an oversized file;
- every report satisfies the schema `scpn_qc_control.pair_spacing_report.v1`, whose packaged copy is byte-identical to the repository's, and a changed report or row does not.

**Limits.** The tests use synthetic designs. The screen assumes independent rectangular bounds; a shared manufacturing correlation, time-dependent tuning and spectator transitions need further inputs.

**Installed artefact.** The preflight builds the wheel offline from the hash-locked environment, installs it in a fresh environment outside the checkout and runs the command from the installed package. It also checks that two builds from separate exports are byte-identical, and that removing or weakening any decision guard of the package makes a test fail.

## Local and CI entry points

- **Environment:** the selected interpreter and hash-locked dependencies in [Contributing](CONTRIBUTING.md).
- **Named make targets:** inspect their declared local scopes only.
- **Full runs:** full `make ci` and `make preflight` belong in CI or in an admitted pre-push environment.
- **Partial preflight:** records omitted checks as not run and never clears whole-repository acceptance.
- **Public CI:** runs on public material only.

## Evidence limits

- **Design screens.** A screen judges declared parameters under a stated uncertainty model and says nothing about fabrication yield.
- **Workflows.** A static workflow policy check is not hosted execution.

**The maintained repository controls do not establish:**

- domain correctness;
- a release or DOI;
- hosted acceptance.
