# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN-QC-CONTROL — command
"""Run the ``scpn-qc-control`` command: one entry point, one subcommand group per capability.

The command carries the project's name. The first group screens the frequency spacing
of declared coupled pairs against a guard:

.. code-block:: text

    scpn-qc-control pair-spacing screen DESIGN MAPPING POLICY

Everything after the action goes unchanged to the capability's own entry point,
:func:`scpn_qc_control.pair_spacing.main`, which writes the report and chooses the exit code.
The capability also runs as a module: ``python -m scpn_qc_control.pair_spacing DESIGN MAPPING POLICY``.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Sequence
from typing import TextIO

from scpn_qc_control import pair_spacing

__all__ = ["main"]

_GROUPS: dict[str, tuple[str, Callable[..., int]]] = {"pair-spacing": ("screen", pair_spacing.main)}

_USAGE = (
    "usage: scpn-qc-control GROUP ACTION ARGUMENTS\n"
    "groups:\n"
    "  pair-spacing  screen DESIGN MAPPING POLICY\n"
    "Run 'scpn-qc-control GROUP ACTION --help' for a group's usage.\n"
    "Exit 0 clear, 1 possible or certain conflict, 2 inadmissible input or arguments, 4 invalid invocation.\n"
)


def main(argv: Sequence[str] | None = None, *, output: TextIO | None = None) -> int:
    """Run one subcommand group and return its exit code.

    Parameters
    ----------
    argv : sequence of str or None, optional
        The group name, its action and that action's arguments, for example
        ``pair-spacing screen DESIGN MAPPING POLICY``. Defaults to the
        process arguments. ``--help`` prints the groups.
    output : text stream or None, optional
        Report destination, defaulting to standard output. It is passed on to the group.

    Returns
    -------
    int
        The group's exit code. 4, with a JSON ``invalid_invocation`` report, when no
        known group and action are named. Help exits zero.

    Examples
    --------
    >>> import io
    >>> stream = io.StringIO()
    >>> main(["pair-spacing", "propose"], output=stream)
    4
    >>> stream.getvalue().splitlines()
    ['{"code": "invalid_arguments", "status": "invalid_invocation"}']
    """
    stream = sys.stdout if output is None else output
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments in (["--help"], ["-h"]):
        stream.write(_USAGE)
        return 0
    group = _GROUPS.get(arguments[0]) if arguments else None
    if group is None or arguments[1:2] != [group[0]]:
        report = {"code": "invalid_arguments", "status": "invalid_invocation"}
        stream.write(json.dumps(report, sort_keys=True, ensure_ascii=False) + "\n")
        return 4
    return group[1](arguments[2:], output=stream)
