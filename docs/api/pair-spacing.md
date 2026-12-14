<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — pair spacing reference
-->

# Pair spacing

`scpn_qc_control.pair_spacing` screens the transition frequencies of declared coupled pairs against one spacing guard. It reads three byte-bound JSON documents: a design with one transition per node and a bounded half-width, a mapping with the undirected edges to screen, and a policy with the guard.

```text
scpn-qc-control pair-spacing screen DESIGN MAPPING POLICY
```

The report has profile `pair-spacing.v1`: the digests of the exact input bytes, the supplied revisions, one row per edge with the nominal, minimum and maximum separation and the signed worst-case margin, and the most severe status. Its structure is the JSON Schema `scpn_qc_control.pair_spacing_report.v1`, hosted in `schemas/` and packaged with the module. All frequencies are exact integers in Hz. The [guide](../pair-spacing.md) defines the three input profiles and the uncertainty model.

**Limits.** The screen judges declared parameters under independent rectangular bounds at a fixed operating point. It is simulated evidence: it does not attest to a fabricated device, a supplier or a yield.

::: scpn_qc_control.pair_spacing
