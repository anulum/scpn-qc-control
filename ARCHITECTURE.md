<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — repository foundation
-->

# Architecture

## Current executable surface

The checkout contains:

- repository validation tooling;
- dedicated tests;
- workflow definitions;
- native documentation.

One domain component of SCPN QC Control is implemented: the pair-spacing screen `scpn_qc_control.pair_spacing`. The metadata lists it as the only capability and its report schema as the only qualified record format; the claim inventory is empty.

## Intended data flow

1. **Estimate.** A typed state estimate is read with its age and uncertainty.
2. **Propose.** An action is proposed within the latency budget and the admissible set; the default is no action.
3. **Admit.** An operator admits or vetoes the proposal, and the decision is recorded.
4. **Screen.** Declared design parameters are checked against a stated policy, and the worst case is reported.

## Ownership

**This project owns** the planned SCPN QC Control records and their boundary rules.

**Owned elsewhere:**

| Responsibility | Owner |
|---|---|
| model simulation | SCPN QC Sim |
| hardware access and submission | SCPN QC HAL |
| analysis of measured data | SCPN QC Analysis |

## Interpretation

- **Proposal is not actuation.** Nothing in a proposal reaches a device without a recorded admission.
- **Screens are bounded statements.** A screen holds for the declared parameters and uncertainty model only.

Read [the documentation architecture](docs/ARCHITECTURE.md) for the planned records, domain rules and schema identifiers.
