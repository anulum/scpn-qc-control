<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — repository foundation
-->

# Decision: keep control decisions and design screens in SCPN QC Control

## Context

A control decision mixed into hardware access or analysis code makes it hard to see which estimate, budget and operator decision led to an action. A dedicated package keeps proposal, admission and actuation as separate recorded steps and keeps design screens bound to the exact inputs they judged.

## Decision

**What SCPN QC Control owns:**

- pair spacing report;
- state estimate;
- action proposal;
- admission record.

**What it imports:** only SCPN QC Sim, SCPN QC HAL and SCPN QC AD, for models, device access and differentiable numerics.

**Owned elsewhere:**

| Responsibility | Owner |
|---|---|
| model simulation | SCPN QC Sim |
| hardware access and submission | SCPN QC HAL |
| analysis of measured data | SCPN QC Analysis |

## Consequences

**What can be qualified now:** repository governance and validation tooling, before domain code exists.

**What it cannot qualify:** unimplemented schemas, checks or records.

**Architectural consequences:**

- Every proposal names its estimate, budget and action set.
- Hardware access stays in SCPN QC HAL and is reached only after admission.
- A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.
