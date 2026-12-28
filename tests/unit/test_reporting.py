"""Unit tests for JSON and text report formatters."""

import json
import re
from pathlib import Path

from openrv.binary.inspector import inspect_elf
from openrv.isa.analyzer import analyze_isa
from openrv.reporting.json_formatter import format_json
from openrv.reporting.text_formatter import format_text
from openrv.validation.validator import validate_elf

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def test_format_json_is_valid_and_has_no_ansi() -> None:
    env = inspect_elf(FIXTURES / "rv64gc.elf")
    rendered = format_json(env)
    assert ANSI_RE.search(rendered) is None
    parsed = json.loads(rendered)
    assert parsed["schema_version"] == "1.0"
    assert parsed["openrv_version"] == "0.1.0"
    assert parsed["command"] == "inspect"


def test_format_text_inspect_contains_key_sections() -> None:
    env = inspect_elf(FIXTURES / "rv64gc.elf")
    out = format_text(env)
    assert "ELF Header:" in out
    assert "ELF64" in out
    assert "lp64d" in out
    assert "Sections:" in out
    assert "Backend:" in out


def test_format_text_isa_separates_declared_and_observed() -> None:
    env = analyze_isa(FIXTURES / "rv64gc.elf")
    out = format_text(env)
    assert "A. Declared ELF RISC-V Architecture Attributes" in out
    assert "B. Statically Observed Disassembly Usage" in out
    assert "not a runtime trace" in out


def test_format_text_validate_includes_disclaimer() -> None:
    env = validate_elf(FIXTURES / "rv64gc.elf", "rv64gc")
    out = format_text(env)
    assert "Result: PASS" in out
    assert "does not prove" in out
    assert "physical CPU" in out
