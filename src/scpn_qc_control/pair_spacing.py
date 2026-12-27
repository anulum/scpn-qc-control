# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN-QC-CONTROL — bounded transition spacing for device co-design
"""Screen bounded transition frequencies along a declared device coupling graph."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO, TypeIs

__all__ = ["main", "screen"]

#: Identifier of the JSON Schema of the report, hosted in ``schemas/`` and packaged.
SCHEMA_ID = "scpn_qc_control.pair_spacing_report.v1"

MAX_BYTES = 1 << 20
MAX_HZ = 2**53 - 1
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _is_object(value: object) -> TypeIs[dict[str, object]]:
    """Return whether ``value`` is a JSON object.

    JSON parsing gives every key of an object as a string, so only the container is checked.
    """
    return isinstance(value, dict)


def _is_array(value: object) -> TypeIs[list[object]]:
    """Return whether ``value`` is a JSON array."""
    return isinstance(value, list)


def _fields(value: object, keys: str) -> dict[str, object]:
    if not _is_object(value) or value.keys() != set(keys.split()):
        raise ValueError(f"expected fields: {keys}")
    return value


def _integer(digits: str) -> int:
    # The interpreter refuses to convert very long numbers with a text of its own.
    try:
        return int(digits)
    except ValueError:
        raise ValueError("JSON integer has too many digits") from None


def _document(raw: object, kind: str, keys: str) -> dict[str, object]:
    if not isinstance(raw, bytes) or len(raw) > MAX_BYTES:
        raise ValueError("expected at most 1 MiB of original document bytes")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique, parse_int=_integer)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("invalid UTF-8 JSON document") from exc
    doc = _fields(value, "profile " + keys)
    if doc["profile"] != f"pair-spacing.{kind}.v1":
        raise ValueError(f"unsupported {kind} profile")
    return doc


def _identifier(value: object) -> str:
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError("invalid identifier")
    return value


def _hz(value: object, minimum: int) -> int:
    if type(value) is not int or not minimum <= value <= MAX_HZ:
        raise ValueError("frequency quantities must be bounded integer Hz")
    return value


@dataclass(frozen=True)
class _Transition:
    label: str
    frequency: int
    width: int


def _nodes(value: object) -> dict[str, _Transition]:
    if not _is_array(value) or not 2 <= len(value) <= 4096:
        raise ValueError("expected 2 to 4096 nodes")
    result: dict[str, _Transition] = {}
    for item in value:
        row = _fields(item, "node transition frequency_hz half_width_hz")
        node = _identifier(row["node"])
        label = _identifier(row["transition"])
        if node in result:
            raise ValueError("duplicate node")
        frequency = _hz(row["frequency_hz"], 1)
        width = _hz(row["half_width_hz"], 0)
        if width >= frequency or width > MAX_HZ - frequency:
            raise ValueError("frequency interval outside the profile")
        result[node] = _Transition(label, frequency, width)
    return result


def _edges(value: object, nodes: dict[str, _Transition]) -> list[tuple[str, str]]:
    if not _is_array(value) or not 1 <= len(value) <= 16384:
        raise ValueError("expected 1 to 16384 edges")
    edges: set[tuple[str, str]] = set()
    for item in value:
        if not _is_array(item) or len(item) != 2:
            raise ValueError("expected a pair of node IDs")
        a, b = sorted(_identifier(node) for node in item)
        if a == b or a not in nodes or b not in nodes or (a, b) in edges:
            raise ValueError("self, unknown or repeated undirected edge")
        edges.add((a, b))
    return sorted(edges)


def screen(design: bytes, mapping: bytes, policy: bytes) -> dict[str, object]:
    """Return an ordered spacing report from three byte-bound JSON documents.

    Parameters
    ----------
    design, mapping, policy : bytes
        Exact bytes in the versioned formats described in docs/pair-spacing.md.

    Returns
    -------
    dict
        The ``pair-spacing.v1`` report: the digests of the three inputs, their revisions,
        one row per declared edge in sorted order and the most severe status.

    Raises
    ------
    ValueError
        A document, quantity, graph identity or digest fails admission.

    Examples
    --------
    Two transitions 50 MHz apart, each known within 5 MHz, screened against a 40 MHz guard:

    >>> import hashlib, json
    >>> nodes = [
    ...     {"node": "A", "transition": "01", "frequency_hz": 5_000_000_000, "half_width_hz": 5_000_000},
    ...     {"node": "B", "transition": "01", "frequency_hz": 5_050_000_000, "half_width_hz": 5_000_000},
    ... ]
    >>> design = json.dumps({"profile": "pair-spacing.design.v1", "revision": "r1",
    ...     "permissions_ref": "example", "unit": "Hz", "nodes": nodes}).encode()
    >>> policy = json.dumps({"profile": "pair-spacing.policy.v1", "policy_id": "p1",
    ...     "gate_family": "g1", "unit": "Hz", "guard_hz": 40_000_000}).encode()
    >>> mapping = json.dumps({"profile": "pair-spacing.mapping.v1", "revision": "m1",
    ...     "design_sha256": hashlib.sha256(design).hexdigest(),
    ...     "policy_sha256": hashlib.sha256(policy).hexdigest(), "edges": [["B", "A"]]}).encode()
    >>> report = screen(design, mapping, policy)
    >>> report["status"], report["rows"][0]["nodes"], report["rows"][0]["minimum_margin_hz"]
    ('clear', ['A', 'B'], 0)
    """
    device = _document(design, "design", "revision permissions_ref unit nodes")
    graph = _document(mapping, "mapping", "revision design_sha256 policy_sha256 edges")
    rules = _document(policy, "policy", "policy_id gate_family unit guard_hz")
    design_sha = hashlib.sha256(design).hexdigest()
    policy_sha = hashlib.sha256(policy).hexdigest()
    if graph["design_sha256"] != design_sha or graph["policy_sha256"] != policy_sha:
        raise ValueError("mapping refers to different design or policy bytes")
    if device["unit"] != "Hz" or rules["unit"] != "Hz":
        raise ValueError("expected cyclic Hz")
    revision = _identifier(device["revision"])
    permissions = _identifier(device["permissions_ref"])
    graph_revision = _identifier(graph["revision"])
    policy_id = _identifier(rules["policy_id"])
    gate_family = _identifier(rules["gate_family"])
    guard = _hz(rules["guard_hz"], 1)
    nodes = _nodes(device["nodes"])
    severity = ("clear", "possible_conflict", "certain_conflict")
    worst = 0
    rows: list[dict[str, object]] = []
    for a, b in _edges(graph["edges"], nodes):
        first, second = nodes[a], nodes[b]
        distance = abs(first.frequency - second.frequency)
        uncertainty = first.width + second.width
        low, high = max(0, distance - uncertainty), distance + uncertainty
        if low >= guard:
            level = 0
        elif high < guard:
            level = 2
        else:
            level = 1
        worst = max(worst, level)
        rows.append(
            dict(
                nodes=[a, b],
                transitions=[first.label, second.label],
                nominal_hz=distance,
                minimum_hz=low,
                maximum_hz=high,
                guard_hz=guard,
                minimum_margin_hz=low - guard,
                status=severity[level],
            )
        )
    return dict(
        profile="pair-spacing.v1",
        producer_version="1",
        evidence="simulated",
        unit="Hz",
        design_sha256=design_sha,
        mapping_sha256=hashlib.sha256(mapping).hexdigest(),
        policy_sha256=policy_sha,
        design_revision=revision,
        mapping_revision=graph_revision,
        permissions_ref=permissions,
        policy_id=policy_id,
        gate_family=gate_family,
        rows=rows,
        status=severity[worst],
    )


def _read(path: Path) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("expected a regular file")
        with open(fd, "rb", closefd=False) as stream:
            return stream.read(MAX_BYTES + 1)
    finally:
        os.close(fd)


def main(argv: Sequence[str] | None = None, *, output: TextIO | None = None) -> int:
    """Run the offline pair-spacing command.

    Parameters
    ----------
    argv : sequence of str or None, optional
        ``DESIGN MAPPING POLICY``, the three input files. Defaults to the process arguments.
    output : text stream or None, optional
        Report destination, defaulting to standard output.

    Returns
    -------
    int
        0 with a report whose status is ``clear``; 1 with a report of a possible or
        certain conflict; 2 with an ``inadmissible`` report naming the reason.
        A malformed invocation exits 2 through the argument parser.
    """
    stream = sys.stdout if output is None else output
    parser = argparse.ArgumentParser(
        prog="scpn-qc-control pair-spacing screen", description=__doc__
    )
    for name in ("design", "mapping", "policy"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    try:
        report = screen(_read(args.design), _read(args.mapping), _read(args.policy))
    except (OSError, ValueError) as exc:
        reason = "cannot open or read input" if isinstance(exc, OSError) else str(exc)
        stream.write(json.dumps({"status": "inadmissible", "reason": reason}) + "\n")
        return 2
    stream.write(json.dumps(report, sort_keys=True, allow_nan=False) + "\n")
    return 0 if report["status"] == "clear" else 1


if __name__ == "__main__":
    sys.exit(main())
