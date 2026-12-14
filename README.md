<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — repository foundation
-->

<p align="center">
  <img src="docs/assets/scpn_qc_control_header.png" width="1280" alt="SCPN QC Control — a clocked feedback loop separates estimation, proposed action and actuation">
</p>

# SCPN QC Control

[![Repository correctness](https://github.com/anulum/scpn-qc-control/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-qc-control/actions/workflows/ci.yml)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/anulum)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/anulum)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

SCPN QC Control is being built as the control package of the SCPN quantum computing repositories: device control, feedback policies, system co-design, state estimates and latency-constrained decisions. It covers:

- typed state estimates with their age and uncertainty;
- an action proposal from an estimate, a latency budget and an admissible action set;
- separate operator admission of a proposal, recorded with any veto or fallback;
- design screens on declared device parameters, such as the frequency spacing of coupled pairs.

SCPN QC Control is part of the **SCPN Quantum Computing Systems** group (SCPN-QUANTUM-COMPUTING-SYSTEMS). The [group and project map](https://github.com/anulum/scpn-quantum-control/blob/main/docs/ecosystem.md) shows the group's repositories, their dependencies and where this repository sits.

**What this checkout holds:** repository validation tooling, documentation and the first implemented capability, a screen of the frequency spacing of declared coupled pairs. Full foundation qualification is in progress.

There is no propose or admit command, no registered record format, and no feedback policy, state estimator or actuation route.

**What does not exist yet:**

- a feedback policy or controller;
- a state estimator;
- an operator admission record;
- a registered record schema;
- any source moved from SCPN Quantum Control.

## Boundary

**What this project owns:**

| Record | Scope |
|---|---|
| Pair spacing report | Worst-case frequency spacing of each declared coupled pair against a guard |
| State estimate | An estimated device state at one time |
| Action proposal | A proposed action from an estimate under a latency budget |
| Admission record | An operator's decision on a proposal |

**Static imports:** only SCPN QC Sim, SCPN QC HAL and SCPN QC AD, for models, device access and differentiable numerics. A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.

**Records read without importing their code:**

| Source | Records consumed |
|---|---|
| SCPN Quantum Control releases | existing device control and feedback at a pinned release, by digest, for parity checks |

**Downstream:** device designers read its screens; operators read its proposals and admission records.

**Explicit non-claims and operating boundaries:**

- A stale estimate, an unavailable timing or an action outside the admissible set is refused.
- A proposal is never an actuation: admission by an operator is a separate, recorded step.
- A design screen reports on declared parameters; it does not attest to a fabricated device.
- Source moves here from SCPN Quantum Control only through a reviewed, history-preserving extraction with a written rollback plan.

## Current tooling

Repository controls inspect:

- metadata and source attribution;
- workflows and dependency alignment;
- native documentation and repository inventory;
- preflight orchestration.

Metadata declares computational-prototype maturity with one implemented capability, the pair-spacing screen, and an empty claim inventory.

## Pair spacing

`scpn_qc_control.pair_spacing` checks the transition frequencies of declared coupled pairs against one spacing guard under bounded uncertainty. The command `scpn-qc-control pair-spacing screen DESIGN MAPPING POLICY` reads three byte-bound JSON documents and prints a `pair-spacing.v1` report with the worst-case margin of every pair in exact integer Hz. It exits 0 when every pair is clear and 1 when a conflict is possible or certain. The report is simulated evidence about declared parameters; it does not attest to a fabricated device. See the [pair spacing reference](docs/api/pair-spacing.md), the [guide](docs/pair-spacing.md) and [Validation](VALIDATION.md#pair-spacing).

- Use the exact environment in [Contributing](CONTRIBUTING.md).
- Full CI and preflight belong in CI or in an explicitly admitted pre-push environment.
- See [Validation](VALIDATION.md) for the maintained validation scope.

## Intended evidence

Every proposal will name the estimate it used with its age, the latency budget and the admissible action set, and every actuation will follow a separate admission record that keeps any operator veto and fallback.

Of the planned record schemas, only the pair spacing report schema is qualified here, through its screen and tests. None is registered.

## Documentation and support

Read [Architecture](ARCHITECTURE.md), [support](SUPPORT.md), [security reporting](SECURITY.md) and [citation metadata](CITATION.cff).

**Not claimed:**

- a hosted service, released package or DOI;
- a public CI status;
- a controlled device, a feedback loop, an admitted action or a fabrication yield.

## Licence

Source is licensed under [AGPL-3.0-or-later](LICENSE). A commercial licence is available through the contact in [NOTICE](NOTICE.md).

<p align="center">
  <a href="https://www.anulum.li">
    <img src="docs/assets/protoscience_logo.png" height="44" alt="PROTOSCIENCE">
  </a>
  <br><br>
  <a href="https://www.anulum.li">
    <img src="docs/assets/brand/anulum_aaa_transparent.png" height="70" alt="ANULUM">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.anulum.li">
    <img src="docs/assets/fortis_studio_logo.jpg" height="70" alt="Fortis Studio">
  </a>
  <br>
  <em>Developed by <a href="https://www.anulum.li">ANULUM</a> / Fortis Studio under PROTOSCIENCE</em>
</p>

## Text and data mining reservation

The rightsholder, Miroslav Šotek (ANULUM), expressly reserves the use of the
works in this repository for text and data mining, including the collection of
this content for, and its use in, training, fine-tuning or evaluating machine
learning and artificial intelligence models, in accordance with Article 4(3) of
Directive (EU) 2019/790 and the national provisions transposing it.

No permission for such use has been granted beyond what the licence in
`LICENSE` grants. This reservation does not change that licence: uses the
licence permits remain permitted on its terms, including its attribution and
share-alike conditions.

Reservation made on 2026-12-02. Requests for permission: contact the
rightsholder through the contact listed in this repository.
