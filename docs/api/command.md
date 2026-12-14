<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — command reference
-->

# The scpn-qc-control command

The package installs one command, named after the project. Each implemented capability with a command is one subcommand group with one action:

```text
scpn-qc-control pair-spacing screen DESIGN MAPPING POLICY
scpn-qc-control --help
```

Everything after the action goes unchanged to that capability, which prints one JSON document and chooses the exit code: 0 when every declared pair is clear, 1 when a conflict is possible or certain, and 2 when an input or the arguments are inadmissible. A missing or unknown group, or another action, is an invalid invocation and exits 4 with a JSON report. The capability also runs as a module: `python -m scpn_qc_control.pair_spacing DESIGN MAPPING POLICY`. See the [pair spacing reference](pair-spacing.md) and the [guide](../pair-spacing.md).

::: scpn_qc_control.command
