<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — repository foundation
-->

# SCPN QC Control

SCPN QC Control is being built as the control package of the SCPN quantum computing repositories, with typed estimates, latency-bounded proposals and operator admission kept as separate recorded steps. Its current executable surface is repository validation tooling and a screen of the frequency spacing of declared coupled pairs, run as `scpn-qc-control pair-spacing screen`. It has no propose or admit command, no registered record format and no actuation route.

A stale estimate, an unavailable timing or an action outside the admissible set is refused, and a proposal is never an actuation.

SCPN QC Control is part of the **SCPN Quantum Computing Systems** group (SCPN-QUANTUM-COMPUTING-SYSTEMS). The [group and project map](https://github.com/anulum/scpn-quantum-control/blob/main/docs/ecosystem.md) shows the group's repositories, their dependencies and where this repository sits.

Read [Architecture](ARCHITECTURE.md), [validation tooling](validation-tooling.md), [data boundaries](THREAT_MODEL.md) and the [repository boundary decision](adr/0001-repository-boundary.md).
