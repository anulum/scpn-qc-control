<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — repository foundation
-->

# Repository architecture

## Current executable tooling

**What it contains:** the repository's metadata, source-provenance, workflow, dependency-alignment, documentation, inventory and preflight controls.

**What each control does:** it inspects its fixed, declared local scope.

**What received metadata cannot do:** select another acceptance policy or grant domain authority.

Foundation qualification is in progress.

## Intended domain boundaries

| Record | Responsibility | Required evidence |
| --- | --- | --- |
| Pair spacing report | Worst-case frequency spacing of each declared coupled pair against a guard | Digests of the exact design, mapping and policy bytes |
| State estimate | An estimated device state at one time | Age, uncertainty and source stated |
| Action proposal | A proposed action from an estimate under a latency budget | Admissible action set and budget named |
| Admission record | An operator's decision on a proposal | Veto and fallback recorded |

## Isolation

- **Offline.** Screens and proposals are computed from their inputs; no device or provider is contacted.
- **Dependencies.** A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.

## Planned record schemas

- `scpn_qc_control.pair_spacing_report.v1`
- `scpn_qc_control.state_estimate.v1`
- `scpn_qc_control.action_proposal.v1`
- `scpn_qc_control.admission_record.v1`

These are planned identifiers. None of them is registered or qualified here.

Read [validation tooling](validation-tooling.md) for the executable repository interfaces.
