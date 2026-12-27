# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN-QC-CONTROL — fixed-frequency pair screening tests
"""Tests of the pair-spacing screen: dispositions, exact bounds, refusals and the schema."""

from __future__ import annotations

import copy
import hashlib
import io
import itertools
import json
import os
import re
import subprocess
import sys
from importlib import resources
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from jsonschema.protocols import Validator

from scpn_qc_control.pair_spacing import MAX_BYTES, MAX_HZ, SCHEMA_ID, main, screen

ROOT = Path(__file__).resolve().parents[1]
COVERED = [
    *(sys.executable, "-m", "coverage", "run"),
    *("--branch", "--parallel-mode", "--source=src"),
]
EX = ROOT / "examples/pair-spacing"
FILES = ("design.json", "mapping.json", "policy.json")
PATHS = [str(EX / name) for name in FILES]
SCHEMA_PATH = ROOT / "schemas" / f"{SCHEMA_ID}.schema.json"
DESIGN: dict[str, Any] = json.loads((EX / FILES[0]).read_bytes())
MAPPING: dict[str, Any] = json.loads((EX / FILES[1]).read_bytes())
POLICY: dict[str, Any] = json.loads((EX / FILES[2]).read_bytes())
HZ_REASON = "frequency quantities must be bounded integer Hz"
INTERVAL_REASON = "frequency interval outside the profile"
EDGE_REASON = "self, unknown or repeated undirected edge"
NODE_FIELDS = "expected fields: node transition frequency_hz half_width_hz"


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _bound(
    design: dict[str, Any], mapping: dict[str, Any], policy: dict[str, Any]
) -> tuple[bytes, bytes, bytes]:
    raw = json.dumps(design).encode()
    guard = json.dumps(policy).encode()
    graph = {**mapping, "design_sha256": _sha(raw), "policy_sha256": _sha(guard)}
    return raw, json.dumps(graph).encode(), guard


def _screen(
    design: dict[str, Any] | None = None,
    mapping: dict[str, Any] | None = None,
    policy: dict[str, Any] | None = None,
) -> dict[str, Any]:
    documents = _bound(
        DESIGN if design is None else design,
        MAPPING if mapping is None else mapping,
        POLICY if policy is None else policy,
    )
    report: dict[str, Any] = screen(*documents)
    return report


def _refused(
    reason: str,
    design: dict[str, Any] | None = None,
    mapping: dict[str, Any] | None = None,
    policy: dict[str, Any] | None = None,
) -> None:
    with pytest.raises(ValueError, match=re.escape(reason)):
        _screen(design, mapping, policy)


def _nodes(*patches: dict[str, Any]) -> dict[str, Any]:
    nodes = [{**node, **patch} for node, patch in zip(DESIGN["nodes"], patches, strict=False)]
    return {**DESIGN, "nodes": nodes + DESIGN["nodes"][len(patches) :]}


def _many(count: int) -> dict[str, Any]:
    return {**DESIGN, "nodes": [{**DESIGN["nodes"][0], "node": f"N{i}"} for i in range(count)]}


def _edges(edges: object) -> dict[str, Any]:
    return {**MAPPING, "edges": edges}


def _guard(guard: object) -> dict[str, Any]:
    return {**POLICY, "guard_hz": guard}


def _run(arguments: list[str]) -> tuple[int, str]:
    stream = io.StringIO()
    return main(arguments, output=stream), stream.getvalue()


def _write(directory: Path, documents: tuple[bytes, bytes, bytes]) -> list[str]:
    directory.mkdir(exist_ok=True)
    paths = [directory / name for name in FILES]
    for path, raw in zip(paths, documents, strict=True):
        path.write_bytes(raw)
    return [str(path) for path in paths]


def test_archived_example_is_a_possible_conflict() -> None:
    """The example's 50 MHz separation with ±5 MHz bounds spans 40 to 60 MHz at a 50 MHz guard."""
    raw = [(EX / name).read_bytes() for name in FILES]
    report: dict[str, Any] = screen(raw[0], raw[1], raw[2])
    rows = report.pop("rows")
    assert report == {
        "profile": "pair-spacing.v1",
        "producer_version": "1",
        "evidence": "simulated",
        "unit": "Hz",
        "design_sha256": _sha(raw[0]),
        "mapping_sha256": _sha(raw[1]),
        "policy_sha256": _sha(raw[2]),
        "design_revision": "design-r1",
        "mapping_revision": "graph-r1",
        "permissions_ref": "synthetic-example",
        "policy_id": "demo-50MHz",
        "gate_family": "synthetic-pair",
        "status": "possible_conflict",
    }
    assert rows == [
        {
            "nodes": ["A", "B"],
            "transitions": ["01", "01"],
            "nominal_hz": 50_000_000,
            "minimum_hz": 40_000_000,
            "maximum_hz": 60_000_000,
            "guard_hz": 50_000_000,
            "minimum_margin_hz": -10_000_000,
            "status": "possible_conflict",
        }
    ]


@pytest.mark.parametrize(
    ("guard", "status", "code"),
    [
        (1, "clear", 0),
        (40_000_000, "clear", 0),
        (40_000_001, "possible_conflict", 1),
        (60_000_000, "possible_conflict", 1),
        (60_000_001, "certain_conflict", 1),
        (MAX_HZ, "certain_conflict", 1),
    ],
)
def test_guard_decides_the_disposition_and_exit_code(
    guard: int, status: str, code: int, tmp_path: Path
) -> None:
    """Separation at least the guard is clear; below it a conflict is possible or certain."""
    result, text = _run(_write(tmp_path, _bound(DESIGN, MAPPING, _guard(guard))))
    report = json.loads(text)
    assert (result, report["status"], report["rows"][0]["status"]) == (code, status, status)
    assert report["rows"][0]["minimum_margin_hz"] == 40_000_000 - guard


def test_all_small_integer_supports_agree_with_enumeration() -> None:
    """Minimum, maximum and disposition equal an exhaustive enumeration of both intervals."""
    for a, b, u, v in itertools.product(range(4, 8), range(4, 8), range(3), range(3)):
        design = _nodes(
            {"frequency_hz": a, "half_width_hz": u}, {"frequency_hz": b, "half_width_hz": v}
        )
        separations = [abs(x - y) for x in range(a - u, a + u + 1) for y in range(b - v, b + v + 1)]
        for guard in (1, 2, 3, 4, 5):
            row = _screen(design, policy=_guard(guard))["rows"][0]
            inside = [distance < guard for distance in separations]
            status = "certain_conflict" if all(inside) else "clear"
            status = "possible_conflict" if any(inside) and not all(inside) else status
            assert (row["minimum_hz"], row["maximum_hz"], row["status"]) == (
                min(separations),
                max(separations),
                status,
            )


def test_rows_are_sorted_and_the_worst_edge_decides() -> None:
    """Edges are undirected, rows are sorted, unlisted nodes are ignored and the worst row wins."""
    design = copy.deepcopy(DESIGN)
    first = design["nodes"][0]
    design["nodes"] += [
        {**first, "node": "C", "transition": "12", "frequency_hz": 5_051_000_000},
        {**first, "node": "D"},
    ]
    report = _screen(design, _edges([["C", "B"], ["B", "A"]]))
    assert report["status"] == "certain_conflict"
    assert [row["nodes"] for row in report["rows"]] == [["A", "B"], ["B", "C"]]
    assert [row["status"] for row in report["rows"]] == ["possible_conflict", "certain_conflict"]
    assert report["rows"][1]["transitions"] == ["01", "12"]
    design["nodes"].reverse()
    reordered = _screen(design, _edges([["A", "B"], ["B", "C"]]))
    assert reordered["rows"] == report["rows"]
    assert reordered["design_sha256"] != report["design_sha256"]
    assert _screen(design, _edges([["A", "B"]]), _guard(40_000_000))["status"] == "clear"


def test_mapping_must_name_the_exact_design_and_policy_bytes() -> None:
    """A mapping bound to other design bytes or other policy bytes is refused."""
    raw, graph, guard = _bound(DESIGN, MAPPING, POLICY)
    for documents in ((raw + b"\n", graph, guard), (raw, graph, guard + b"\n")):
        with pytest.raises(ValueError, match="mapping refers to different design or policy bytes"):
            screen(*documents)


def test_document_size_limit_is_exact() -> None:
    """A document of exactly 1 MiB is read; one byte more, or text, is refused."""
    raw = json.dumps(DESIGN).encode().ljust(MAX_BYTES)
    guard = json.dumps(POLICY).encode()
    graph = {**MAPPING, "design_sha256": _sha(raw), "policy_sha256": _sha(guard)}
    mapping = json.dumps(graph).encode()
    assert screen(raw, mapping, guard)["design_sha256"] == _sha(raw)
    oversized: list[Any] = [raw + b" ", raw.decode()]
    for document in oversized:
        with pytest.raises(ValueError, match="expected at most 1 MiB of original document bytes"):
            screen(document, mapping, guard)


def test_an_integer_beyond_the_reader_is_named() -> None:
    """A number with more digits than the interpreter converts has a reason of its own."""
    _, graph, guard = _bound(DESIGN, MAPPING, POLICY)
    with pytest.raises(ValueError, match="^JSON integer has too many digits$"):
        screen(b'{"revision": ' + b"9" * 5000 + b"}", graph, guard)


@pytest.mark.parametrize("raw", [b"\xff", b"{", b"[" * 200_000])
def test_malformed_json_is_refused(raw: bytes) -> None:
    """Invalid UTF-8, truncated JSON and runaway nesting are refused."""
    _, graph, guard = _bound(DESIGN, MAPPING, POLICY)
    with pytest.raises(ValueError, match="invalid UTF-8 JSON document"):
        screen(raw, graph, guard)


def test_documents_are_closed_versioned_objects() -> None:
    """Duplicate keys, another profile, a missing or extra field and a non-object are refused."""
    raw, graph, guard = _bound(DESIGN, MAPPING, POLICY)
    repeated = graph.replace(b'"revision"', b'"revision": "duplicate", "revision"')
    with pytest.raises(ValueError, match="duplicate JSON key"):
        screen(raw, repeated, guard)
    _refused("unsupported design profile", {**DESIGN, "profile": "pair-spacing.design.v2"})
    _refused("unsupported mapping profile", mapping={**MAPPING, "profile": "pair-spacing.v1"})
    _refused("unsupported policy profile", policy={**POLICY, "profile": "pair-spacing.design.v1"})
    design_fields = "expected fields: profile revision permissions_ref unit nodes"
    _refused(design_fields, {**DESIGN, "note": "x"})
    _refused(design_fields, {key: value for key, value in DESIGN.items() if key != "unit"})
    with pytest.raises(ValueError, match=design_fields):
        screen(b"[]", graph, guard)
    _refused(NODE_FIELDS, _nodes({"unknown": 1}))
    _refused(NODE_FIELDS, {**DESIGN, "nodes": ["A", "B"]})


def test_unit_is_hz_in_design_and_policy() -> None:
    """Another unit in the design or in the policy is refused."""
    _refused("expected cyclic Hz", {**DESIGN, "unit": "MHz"})
    _refused("expected cyclic Hz", policy={**POLICY, "unit": "MHz"})


def test_identifiers_are_bounded_ascii_names() -> None:
    """1 to 64 letters, digits, dots, underscores or hyphens, starting with a letter or digit."""
    report = _screen(
        {**DESIGN, "revision": "a" * 64, "permissions_ref": "0"},
        {**MAPPING, "revision": "r.1_b-c"},
        {**POLICY, "policy_id": "P", "gate_family": "9z"},
    )
    assert (report["design_revision"], report["permissions_ref"]) == ("a" * 64, "0")
    assert (report["mapping_revision"], report["policy_id"], report["gate_family"]) == (
        "r.1_b-c",
        "P",
        "9z",
    )
    for value in ("", "a" * 65, "-a", "a b", 7, None):
        _refused("invalid identifier", {**DESIGN, "revision": value})
    _refused("invalid identifier", {**DESIGN, "permissions_ref": ""})
    _refused("invalid identifier", mapping={**MAPPING, "revision": ""})
    _refused("invalid identifier", policy={**POLICY, "policy_id": ""})
    _refused("invalid identifier", policy={**POLICY, "gate_family": ""})
    _refused("invalid identifier", _nodes({"transition": ""}))
    _refused("invalid identifier", _nodes({"node": 7}))
    _refused("invalid identifier", mapping=_edges([["A", 7]]))


@pytest.mark.parametrize("value", [True, 5e9, "5", 0, -1, MAX_HZ + 1])
def test_frequencies_and_guards_are_bounded_integers(value: object) -> None:
    """A frequency or guard that is not an integer from 1 to 2**53 - 1 is refused."""
    _refused(HZ_REASON, _nodes({"frequency_hz": value}))
    _refused(HZ_REASON, policy=_guard(value))


@pytest.mark.parametrize("value", [False, 0.0, -1, MAX_HZ + 1])
def test_half_widths_are_bounded_integers(value: object) -> None:
    """A half-width that is not an integer from 0 to 2**53 - 1 is refused."""
    _refused(HZ_REASON, _nodes({"half_width_hz": value}))


def test_frequency_bounds_are_exact_and_output_stays_integer() -> None:
    """1 Hz and 2**53 - 1 Hz are admitted, and the separation next to the ceiling is exact."""
    design = _nodes(
        {"frequency_hz": 1, "half_width_hz": 0}, {"frequency_hz": MAX_HZ, "half_width_hz": 0}
    )
    row = _screen(design, policy=_guard(MAX_HZ - 1))["rows"][0]
    assert (row["nominal_hz"], row["minimum_hz"], row["maximum_hz"]) == (MAX_HZ - 1,) * 3
    assert (row["minimum_margin_hz"], row["status"]) == (0, "clear")
    assert all(type(row[key]) is int for key in ("nominal_hz", "minimum_hz", "maximum_hz"))


def test_interval_must_stay_inside_the_profile() -> None:
    """The lower end stays above zero and the upper end at or below 2**53 - 1."""
    _refused(INTERVAL_REASON, _nodes({"frequency_hz": 5, "half_width_hz": 5}))
    _refused(INTERVAL_REASON, _nodes({"half_width_hz": MAX_HZ}))
    high = 2**52 + 5
    admitted = _nodes({"frequency_hz": high, "half_width_hz": MAX_HZ - high})
    assert _screen(admitted)["rows"][0]["maximum_hz"] == MAX_HZ - 5_050_000_000 + 5_000_000
    _refused(INTERVAL_REASON, _nodes({"frequency_hz": high, "half_width_hz": MAX_HZ - high + 1}))
    assert _screen(_nodes({"frequency_hz": 5, "half_width_hz": 4}))["status"] == "clear"


def test_node_count_limit_is_exact() -> None:
    """2 to 4,096 unique nodes are read."""
    assert _screen(_many(4096), _edges([["N0", "N4095"]]))["status"] == "certain_conflict"
    _refused("expected 2 to 4096 nodes", _many(4097), _edges([["N0", "N1"]]))
    _refused("expected 2 to 4096 nodes", _many(1), _edges([["N0", "N0"]]))
    _refused("expected 2 to 4096 nodes", {**DESIGN, "nodes": "AB"})
    _refused("duplicate node", _nodes({"node": "B"}))


def test_edge_count_limit_is_exact() -> None:
    """1 to 16,384 unique undirected edges are read."""
    pairs = [[f"N{i}", f"N{j}"] for i, j in itertools.combinations(range(182), 2)]
    report = _screen(_many(182), _edges(pairs[:16384]))
    assert len(report["rows"]) == 16384
    assert report["rows"] == sorted(report["rows"], key=lambda row: row["nodes"])
    _refused("expected 1 to 16384 edges", _many(182), _edges(pairs[:16385]))
    _refused("expected 1 to 16384 edges", mapping=_edges([["A", "B"]] * 16385))
    _refused("expected 1 to 16384 edges", mapping=_edges([]))
    _refused("expected 1 to 16384 edges", mapping=_edges("AB"))


@pytest.mark.parametrize("edge", [["A"], ["A", "B", "A"], "AB", {"A": 1, "B": 2}])
def test_an_edge_is_a_list_of_two_nodes(edge: object) -> None:
    """Another length or another JSON type is not an edge."""
    _refused("expected a pair of node IDs", mapping=_edges([edge]))


@pytest.mark.parametrize(
    "edges", [[["A", "A"]], [["A", "C"]], [["0", "A"]], [["A", "B"], ["B", "A"]]]
)
def test_self_unknown_and_repeated_edges_are_refused(edges: list[list[str]]) -> None:
    """A self-loop, an edge to an undeclared node and a repeated undirected edge are refused."""
    _refused(EDGE_REASON, mapping=_edges(edges))


def test_entry_point_prints_the_report(capsys: pytest.CaptureFixture[str]) -> None:
    """The entry point prints the screen's report for the example and exits 1."""
    code, text = _run(PATHS)
    report = json.loads(text)
    assert code == 1
    assert text == json.dumps(report, sort_keys=True) + "\n"
    assert report == screen(*((EX / name).read_bytes() for name in FILES))
    assert main(PATHS) == 1
    assert capsys.readouterr().out == text


def test_entry_point_reports_inadmissible_inputs(tmp_path: Path) -> None:
    """A stale digest, a missing file, a directory and an oversized file exit 2 with the reason."""
    raw, graph, guard = _bound(DESIGN, MAPPING, POLICY)
    cases = [
        (
            _write(tmp_path / "stale", (raw + b" ", graph, guard)),
            "mapping refers to different design",
        ),
        ([str(tmp_path / "absent.json"), *PATHS[1:]], "cannot open or read input"),
        ([str(tmp_path), *PATHS[1:]], "expected a regular file"),
        (
            _write(tmp_path / "large", (raw.ljust(MAX_BYTES + 1), graph, guard)),
            "expected at most 1 MiB",
        ),
    ]
    for arguments, reason in cases:
        code, text = _run(arguments)
        refusal = json.loads(text)
        assert (code, refusal["status"], sorted(refusal)) == (
            2,
            "inadmissible",
            ["reason", "status"],
        )
        assert refusal["reason"].startswith(reason)


def test_entry_point_refuses_a_named_pipe_without_blocking(tmp_path: Path) -> None:
    """A named pipe is not a regular file and is refused at once."""
    fifo = tmp_path / "design.json"
    os.mkfifo(fifo)
    code, text = _run([str(fifo), *PATHS[1:]])
    assert (code, json.loads(text)) == (
        2,
        {"status": "inadmissible", "reason": "expected a regular file"},
    )


def test_entry_point_needs_three_files(capsys: pytest.CaptureFixture[str]) -> None:
    """A malformed invocation exits 2 through the argument parser."""
    with pytest.raises(SystemExit) as raised:
        _run(PATHS[:2])
    assert raised.value.code == 2
    assert "scpn-qc-control pair-spacing screen" in capsys.readouterr().err


def test_module_runs_as_a_script() -> None:
    """``python -m scpn_qc_control.pair_spacing`` reads its process arguments and exits with the entry point's code."""
    result = subprocess.run(
        [*COVERED, "-m", "scpn_qc_control.pair_spacing", *PATHS],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert result.returncode == 1, result.stderr
    assert json.loads(result.stdout)["profile"] == "pair-spacing.v1"


def _validator() -> Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert schema["$id"] == SCHEMA_ID
    return Draft202012Validator(schema)


def test_packaged_schema_equals_repository_schema() -> None:
    """Keep the packaged schema byte-identical to the repository's schema."""
    packaged = resources.files("scpn_qc_control").joinpath(
        "schemas/pair_spacing_report.v1.schema.json"
    )
    assert packaged.read_bytes() == SCHEMA_PATH.read_bytes()


def test_every_report_satisfies_the_schema() -> None:
    """Reports of each disposition and at the frequency bounds validate."""
    validator = _validator()
    extremes = _nodes(
        {"frequency_hz": 1, "half_width_hz": 0}, {"frequency_hz": MAX_HZ, "half_width_hz": 0}
    )
    reports = (
        _screen(),
        _screen(policy=_guard(1)),
        _screen(policy=_guard(MAX_HZ)),
        _screen(extremes, policy=_guard(MAX_HZ)),
        _screen(_many(64), _edges([[f"N{i}", f"N{i + 1}"] for i in range(63)])),
    )
    for report in reports:
        assert list(validator.iter_errors(json.loads(json.dumps(report)))) == []


@pytest.mark.parametrize(
    "change",
    [
        {"profile": "pair-spacing.v2"},
        {"producer_version": "2"},
        {"evidence": "measured"},
        {"unit": "MHz"},
        {"status": "unknown"},
        {"design_sha256": "A" * 64},
        {"policy_id": ""},
        {"rows": []},
        {"extra": 1},
    ],
)
def test_the_schema_refuses_a_changed_report(change: dict[str, Any]) -> None:
    """A report with a changed constant, format or field does not satisfy the schema."""
    report = _screen()
    assert list(_validator().iter_errors({**report, **change})) != []
    without = {key: value for key, value in report.items() if key != "rows"}
    assert list(_validator().iter_errors(without)) != []


@pytest.mark.parametrize(
    "change",
    [
        {"nodes": ["A"]},
        {"transitions": ["01", "01", "01"]},
        {"nominal_hz": 5.5},
        {"minimum_hz": -1},
        {"guard_hz": 0},
        {"maximum_hz": MAX_HZ + 1},
        {"status": "unknown"},
        {"note": "x"},
    ],
)
def test_the_schema_refuses_a_changed_row(change: dict[str, Any]) -> None:
    """A row with a changed shape, bound or field does not satisfy the schema."""
    report = _screen()
    report["rows"] = [{**report["rows"][0], **change}]
    assert list(_validator().iter_errors(report)) != []
