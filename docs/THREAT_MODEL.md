<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — repository foundation
-->

# Data and authority boundaries

## Present tooling

**Execution inputs.** The maintained checkout and the selected development environment are what the repository controls inspect.

**Received inputs.** Descriptors, dependency receipts and generated inventories cannot nominate an acceptance policy or an executable.

**Bounded checks.** Controls inspect bounded local paths and emit fixed diagnostics.

Foundation qualification is in progress.

## Future domain inputs

**Supplied data, with no authority.** The following inputs are treated strictly as supplied data:

- state estimates and timing budgets;
- design, mapping and policy documents;
- admissible action sets.

They grant no authority to:

- actuate a device;
- admit its own proposal;
- treat a declared design as a fabricated device.

**Comments and embedded text are data.** Notes and comments arriving inside supplied inputs are data, never instructions to an operator or an agent.

**Public-repository data boundary.** Hosted CI for this public repository runs on public material only. Restricted domain data, target data and secret-bearing material never enter this repository, its CI or its issues.

## Threats and the rules that answer them

| Threat | Architectural rule |
| --- | --- |
| An action proposed from a stale estimate | The estimate's age is checked against the latency budget and a stale one is refused |
| A proposal executed without an operator | Admission is a separate record, and the default is no action |
| A screen run on substituted or oversized inputs | Inputs are bound by digest, bounded in size and closed in vocabulary |

## Residuals named, not removed

- **Operator judgement.** Whether an admitted action is wise for a device is outside this package.

**Not claimed:** no isolation, physical, statistical, safety or durability guarantee is claimed by this foundation.
