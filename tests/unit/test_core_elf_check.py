"""Unit tests for openrv.core.elf_check."""

import struct
from pathlib import Path

from openrv.core.elf_check import validate_elf_file


def _make_elf_bytes(ei_class: int = 2, ei_data: int = 1, e_type: int = 2, e_machine: int = 243) -> bytes:
    size = 64 if ei_class == 2 else 52
    buf = bytearray(size)
    buf[0:4] = b"\x7fELF"
    buf[4] = ei_class
    buf[5] = ei_data
    buf[6] = 1  # EV_CURRENT
    endian = "<" if ei_data == 1 else ">"
    struct.pack_into(f"{endian}HH", buf, 16, e_type, e_machine)
    return bytes(buf)


def test_validate_elf_file_valid_rv64(tmp_path: Path) -> None:
    elf = tmp_path / "ok.elf"
    elf.write_bytes(_make_elf_bytes(ei_class=2, ei_data=1, e_type=2, e_machine=243))
    preview, diag = validate_elf_file(elf)
    assert diag is None
    assert preview is not None
    assert preview.elf_class == "ELF64"
    assert preview.endianness == "little"
    assert preview.elf_type_raw == 2
    assert preview.machine_raw == 243
    assert preview.file_size == 64


def test_validate_elf_file_missing(tmp_path: Path) -> None:
    preview, diag = validate_elf_file(tmp_path / "nope.elf")
    assert preview is None
    assert diag is not None
    assert diag.code == "file_not_found"


def test_validate_elf_file_directory(tmp_path: Path) -> None:
    preview, diag = validate_elf_file(tmp_path)
    assert preview is None
    assert diag is not None
    assert diag.code == "not_a_file"


def test_validate_elf_file_empty(tmp_path: Path) -> None:
    elf = tmp_path / "empty.elf"
    elf.write_bytes(b"")
    preview, diag = validate_elf_file(elf)
    assert preview is None
    assert diag is not None
    assert diag.code == "empty_file"


def test_validate_elf_file_non_elf(tmp_path: Path) -> None:
    txt = tmp_path / "hello.txt"
    txt.write_text("not an elf file at all", encoding="utf-8")
    preview, diag = validate_elf_file(txt)
    assert preview is None
    assert diag is not None
    assert diag.code == "not_an_elf"


def test_validate_elf_file_truncated_header(tmp_path: Path) -> None:
    elf = tmp_path / "trunc.elf"
    elf.write_bytes(_make_elf_bytes(ei_class=2)[:32])
    preview, diag = validate_elf_file(elf)
    assert preview is None
    assert diag is not None
    assert diag.code == "malformed_elf"
    assert "truncated" in diag.message


def test_validate_elf_file_invalid_class(tmp_path: Path) -> None:
    elf = tmp_path / "badclass.elf"
    elf.write_bytes(_make_elf_bytes(ei_class=99))
    preview, diag = validate_elf_file(elf)
    assert preview is None
    assert diag is not None
    assert diag.code == "malformed_elf"
