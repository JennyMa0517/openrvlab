"""Unit tests for openrv.binary.inspector."""

from pathlib import Path

from openrv.binary.inspector import inspect_elf
from openrv.core.models import STATUS_ERROR, STATUS_SUCCESS

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def test_inspect_elf_rv64_fixture() -> None:
    env = inspect_elf(FIXTURES / "rv64gc.elf")
    assert env["schema_version"] == "1.0"
    assert env["command"] == "inspect"
    assert env["status"] == STATUS_SUCCESS
    data = env["data"]
    assert data["header"]["elf_class"] == "ELF64"
    assert data["header"]["endianness"] == "little"
    assert data["header"]["machine"] == "RISC-V"
    assert data["header"]["abi"] == "lp64d"
    assert data["file_size_bytes"] > 0
    assert data["size_summary"]["text_bytes"] > 0
    assert data["backend"]["readelf"]["name"]
    assert any(s["name"] == ".text" for s in data["sections"])
    assert len(data["segments"]) >= 1
    assert data["symbols"]["count"] is not None


def test_inspect_elf_relocations_in_object() -> None:
    env = inspect_elf(FIXTURES / "rv64gc.o")
    assert env["status"] == STATUS_SUCCESS
    assert env["data"]["relocations"]["count"] == 14


def test_inspect_elf_missing_tool() -> None:
    env = inspect_elf(FIXTURES / "rv64gc.elf", search_path="")
    assert env["status"] == STATUS_ERROR
    assert env["diagnostics"][0]["code"] == "tool_not_found"


def test_inspect_elf_missing_file(tmp_path: Path) -> None:
    env = inspect_elf(tmp_path / "missing.elf")
    assert env["status"] == STATUS_ERROR
    assert env["diagnostics"][0]["code"] == "file_not_found"


def test_inspect_elf_non_elf(tmp_path: Path) -> None:
    txt = tmp_path / "plain.txt"
    txt.write_text("hello world", encoding="utf-8")
    env = inspect_elf(txt)
    assert env["status"] == STATUS_ERROR
    assert env["diagnostics"][0]["code"] == "not_an_elf"
