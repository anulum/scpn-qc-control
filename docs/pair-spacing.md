<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-CONTROL — bounded transition spacing for device co-design
-->

# Fixed-frequency pair screening

Run the installed command from the repository root; `python -m scpn_qc_control.pair_spacing` with the same three files prints the same report.

```sh
scpn-qc-control pair-spacing screen \
  examples/pair-spacing/design.json examples/pair-spacing/mapping.json examples/pair-spacing/policy.json
```

The example intentionally exits 1: the command exits 0 when every pair is clear, 1 when a conflict is possible or certain, and 2 with an `inadmissible` report when an input is refused. Node A has a 5.000 GHz transition, B has a 5.050 GHz transition and each frequency has a deterministic ±5 MHz bound. Their absolute separation spans [40,60] MHz. At a 50 MHz guard the pair can collide. A guard of exactly 40 MHz is clear. At exactly 60 MHz a collision remains possible and above 60 MHz it is certain. The criterion is strict separation < guard.

## Input and output

The public library entry `screen(design, mapping, policy)` takes three original UTF-8 JSON **byte strings**. Use the reader as a sidecar to a design system. Each file must be regular and at most 1 MiB. The vocabulary is closed and duplicate JSON keys fail admission. Pass units as Hz, with integers in the exact interoperable range 1 through 2⁵³−1 for frequencies and guards. Nonnegative uncertainty bounds must keep both endpoints in that range. An identifier is 1–64 ASCII letters, digits, dots, underscores or hyphens, beginning with a letter or digit. Permissions references are opaque local identifiers and carry no authorisation of their own.

| File | Required fields |
|---|---|
| design | `profile=pair-spacing.design.v1`, `revision`, `permissions_ref`, `unit=Hz`, `nodes`. Each node has `node`, `transition`, `frequency_hz`, `half_width_hz`. One transition per node, 2–4096 unique nodes. |
| mapping | `profile=pair-spacing.mapping.v1`, `revision`, `design_sha256`, `policy_sha256`, `edges`. Each edge is a two-element array of distinct node IDs. Supply 1–16384 unique undirected edges. Unlisted pairs are outside the screen. |
| policy | `profile=pair-spacing.policy.v1`, `policy_id`, `gate_family`, `unit=Hz`, `guard_hz`. Freeze and archive the policy before screening. Its review and effective dates belong to the policy owner. |

The mapping references the exact bytes of the design and policy, including final newlines. Archive all three inputs together. A regenerated mapping can bind a deliberate revision. A stale digest is refused. For an admitted edge let d be the absolute difference of nominal frequencies and u the sum of the half-widths. Its support under this rectangular uncertainty model is [max(0,d−u),d+u]. A shared manufacturing correlation needs its own joint support. The report identifies both transitions, nominal/minimum/maximum spacing, guard, worst-case signed margin (minimum minus guard) and disposition. Sort the two node IDs and then all rows lexicographically. Overall status is the most severe edge. All-clear gives exit 0, possible/certain conflict gives exit 1 and inadmissible input gives exit 2. Usage errors go to stderr. The library raises ValueError for invalid documents.

The JSON report has profile `pair-spacing.v1` and the JSON Schema `scpn_qc_control.pair_spacing_report.v1`. It records the model, producer version, three SHA-256 digests, supplied revisions, permissions reference and policy identity. These bind a calculation to artefacts. They do not attest to the supplier or establish physical yield. The rule covers the declared undirected edges and transitions at a fixed operating point. Time-dependent tuning trajectories, spectator-transition rules and chance of collision require additional physical inputs. The caller owns placement decisions.
