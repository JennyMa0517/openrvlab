"""Unit tests for openrv.validation.validator."""

import json
from pathlib import Path

from openrv.core.models import STATUS_ERROR, STATUS_SUCCESS, STATUS_VALIDATION_FAILED
from openrv.validation.validator import validate_elf

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def test_validate_rv64gc_against_matching_profile() -> None:
    env = validate_elf(FIXTURES / "rv64gc.elf", "rv64gc")
    assert env["schema_version"] == "1.0"
    assert env["command"] == "validate"
    assert env["status"] == STATUS_SUCCESS
    assert env["data"]["result"] == "pass"
    assert env["data"]["summary"]["fail"] == 0
    assert "physical CPU" in env["data"]["disclaimer"]


def test_validate_rv32imac_against_matching_profile() -> None:
    env = validate_elf(FIXTURES / "rv32imac.elf", "rv32imac")
    assert env["status"] == STATUS_SUCCESS
    assert env["data"]["result"] == "pass"
    assert env["data"]["summary"]["fail"] == 0


def test_validate_rv64gc_against_rv32imac_fails() -> None:
    env = validate_elf(FIXTURES / "rv64gc.elf", "rv32imac")
    assert env["status"] == STATUS_VALIDATION_FAILED
    assert env["data"]["result"] == "fail"
    assert env["data"]["summary"]["fail"] > 0
    by_id = {c["id"]: c["status"] for c in env["data"]["checks"]}
    assert by_id["elf.class"] == "fail"
    assert by_id["elf.abi"] == "fail"
    assert by_id["ext.disallowed.d"] == "fail"


def test_validate_custom_profile_disallowed_observed_extension(tmp_path: Path) -> None:
    custom = tmp_path / "no_mul.json"
    custom.write_text(
        json.dumps(
            {
                "name": "no-mul",
                "expectations": {
                    "elf_class": "ELF64",
                    "disallowed_observed_extensions": ["M"],
                },
            }
        ),
        encoding="utf-8",
    )
    env = validate_elf(FIXTURES / "rv64gc.elf", str(custom))
    assert env["status"] == STATUS_VALIDATION_FAILED
    by_id = {c["id"]: c["status"] for c in env["data"]["checks"]}
    assert by_id["ext.disallowed_observed.m"] == "fail"


def test_validate_missing_profile_returns_error() -> None:
    env = validate_elf(FIXTURES / "rv64gc.elf", "no-such-profile")
    assert env["status"] == STATUS_ERROR
    assert env["diagnostics"][0]["code"] == "profile_not_found"


def test_validate_missing_tools_returns_error() -> None:
    env = validate_elf(FIXTURES / "rv64gc.elf", "rv64gc", search_path="")
    assert env["status"] == STATUS_ERROR
    assert any(d["code"] == "tool_not_found" for d in env["diagnostics"])
