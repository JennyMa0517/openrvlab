"""Unit tests for openrv.core.tools."""

import os
import stat
from pathlib import Path

import pytest

from openrv.core.tools import (
    detect_tool_flavor,
    discover_tool,
    missing_tool_diagnostic,
    parse_version_output,
)


def test_parse_version_output_gnu() -> None:
    raw = (
        "GNU readelf (GNU Binutils for Ubuntu) 2.46\n"
        "Copyright (C) 2026 Free Software Foundation, Inc.\n"
        "This program is free software; you may redistribute it under the terms of\n"
        "the GNU General Public License version 3 or (at your option) any later version.\n"
        "This program has absolutely no warranty.\n"
    )
    assert parse_version_output(raw) == "GNU readelf (GNU Binutils for Ubuntu) 2.46"


def test_parse_version_output_homebrew_llvm() -> None:
    raw = "Homebrew LLVM version 23.1.8\n  Optimized build.\n"
    assert parse_version_output(raw) == "Homebrew LLVM version 23.1.8"


def test_parse_version_output_llvm() -> None:
    raw = "LLVM (http://llvm.org/):\n  LLVM version 18.1.3\n  Optimized build.\n"
    assert parse_version_output(raw) == "LLVM version 18.1.3"


def test_parse_version_output_empty() -> None:
    assert parse_version_output("   \n\n  ") is None


def test_detect_tool_flavor() -> None:
    assert detect_tool_flavor("riscv64-linux-gnu-readelf") == "gnu"
    assert detect_tool_flavor("readelf") == "gnu"
    assert detect_tool_flavor("llvm-readelf") == "llvm"
    assert detect_tool_flavor("llvm-objdump") == "llvm"


def test_discover_tool_empty_search_path_returns_none() -> None:
    assert discover_tool("readelf", search_path="") is None
    assert discover_tool("objdump", search_path="") is None


def test_discover_tool_invalid_role_raises() -> None:
    with pytest.raises(ValueError):
        discover_tool("gdb")  # type: ignore[arg-type]


def test_discover_tool_finds_mock_tool_and_version(tmp_path: Path) -> None:
    fake_bin = tmp_path / "llvm-readelf"
    fake_bin.write_text("#!/bin/sh\necho 'LLVM version 19.0.0'\n", encoding="utf-8")
    fake_bin.chmod(fake_bin.stat().st_mode | stat.S_IXUSR)

    tool = discover_tool("readelf", search_path=str(tmp_path))
    assert tool is not None
    assert tool.role == "readelf"
    assert tool.name == "llvm-readelf"
    assert tool.flavor == "llvm"
    assert tool.version == "LLVM version 19.0.0"
    assert Path(tool.path) == fake_bin


def test_discover_tool_prefers_riscv_prefixed_over_generic(tmp_path: Path) -> None:
    for name, ver in (
        ("readelf", "GNU readelf 2.40"),
        ("llvm-readelf", "LLVM version 18.0"),
        ("riscv64-linux-gnu-readelf", "GNU readelf (RISC-V) 2.42"),
    ):
        script = tmp_path / name
        script.write_text(f"#!/bin/sh\necho '{ver}'\n", encoding="utf-8")
        script.chmod(script.stat().st_mode | stat.S_IXUSR)

    tool = discover_tool("readelf", search_path=os.fspath(tmp_path))
    assert tool is not None
    assert tool.name == "riscv64-linux-gnu-readelf"
    assert tool.flavor == "gnu"
    assert tool.version == "GNU readelf (RISC-V) 2.42"


def test_missing_tool_diagnostic_contains_hint() -> None:
    diag = missing_tool_diagnostic("objdump")
    assert diag.level == "error"
    assert diag.code == "tool_not_found"
    assert "objdump" in diag.message
    assert diag.hint is not None
    assert "binutils" in diag.hint.lower()
