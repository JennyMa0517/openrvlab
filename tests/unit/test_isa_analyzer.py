"""Unit tests for openrv.isa.analyzer."""

from pathlib import Path

from openrv.core.models import STATUS_ERROR, STATUS_SUCCESS
from openrv.isa.analyzer import analyze_isa

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def test_analyze_isa_separates_declared_and_observed() -> None:
    env = analyze_isa(FIXTURES / "rv64gc.elf")
    assert env["schema_version"] == "1.0"
    assert env["command"] == "isa"
    assert env["status"] == STATUS_SUCCESS
    data = env["data"]
    assert "declared_attributes" in data
    assert "observed_disassembly" in data
    assert "supported_isa" not in data

    declared = data["declared_attributes"]
    assert declared["source"] == "elf_riscv_attributes"
    assert declared["available"] is True
    assert declared["parsed_arch"]["base_isa"] == "rv64i"
    assert "d" in declared["parsed_arch"]["extension_names"]

    observed = data["observed_disassembly"]
    assert observed["source"] == "static_disassembly"
    assert observed["available"] is True
    assert observed["total_decoded_instructions"] > 0
    # Sample has no floating-point instructions, so D is declared but NOT observed!
    assert "D" not in observed["inferred_extension_names"]
    assert "M" in observed["inferred_extension_names"]
    assert "C" in observed["inferred_extension_names"]
    assert data["limitations"]


def test_analyze_isa_rv32_fixture() -> None:
    env = analyze_isa(FIXTURES / "rv32imac.elf")
    assert env["status"] == STATUS_SUCCESS
    assert env["data"]["declared_attributes"]["parsed_arch"]["base_isa"] == "rv32i"
    assert env["data"]["declared_attributes"]["parsed_arch"]["xlen"] == 32


def test_analyze_isa_missing_all_tools() -> None:
    env = analyze_isa(FIXTURES / "rv64gc.elf", search_path="")
    assert env["status"] == STATUS_ERROR
    codes = {d["code"] for d in env["diagnostics"]}
    assert "tool_not_found" in codes


def test_analyze_isa_non_elf(tmp_path: Path) -> None:
    txt = tmp_path / "notelf.bin"
    txt.write_bytes(b"hello world")
    env = analyze_isa(txt)
    assert env["status"] == STATUS_ERROR
    assert env["diagnostics"][0]["code"] == "not_an_elf"
