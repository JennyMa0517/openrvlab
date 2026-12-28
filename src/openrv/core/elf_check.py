"""Lightweight pure-Python ELF input validation before invoking external tools."""

from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path

from openrv.core.models import Diagnostic

ELF_MAGIC = b"\x7fELF"
ELFCLASS32 = 1
ELFCLASS64 = 2
ELFDATA2LSB = 1
ELFDATA2MSB = 2

MIN_EHDR_SIZE = {
    ELFCLASS32: 52,
    ELFCLASS64: 64,
}


@dataclass(frozen=True)
class ElfHeaderPreview:
    """Basic validated fields read directly from the first 64 bytes of an ELF file."""

    file_size: int
    elf_class: str
    endianness: str
    elf_type_raw: int
    machine_raw: int


def validate_elf_file(path: Path) -> tuple[ElfHeaderPreview | None, Diagnostic | None]:
    """Verify that ``path`` exists, is readable, and has a valid ELF header prefix.

    Returns ``(preview, None)`` on success or ``(None, diagnostic)`` on failure.
    """
    if not path.exists():
        return None, Diagnostic(
            level="error",
            code="file_not_found",
            message=f"Input file does not exist: {path}",
            hint="Verify the file path and try again.",
        )

    if path.is_dir():
        return None, Diagnostic(
            level="error",
            code="not_a_file",
            message=f"Input path is a directory, not an ELF file: {path}",
            hint="Provide a path to a compiled ELF file.",
        )

    if not path.is_file():
        return None, Diagnostic(
            level="error",
            code="not_a_file",
            message=f"Input path is not a regular file: {path}",
            hint="Provide a path to a regular ELF file.",
        )

    try:
        file_size = path.stat().st_size
        with path.open("rb") as handle:
            header = handle.read(64)
    except PermissionError:
        return None, Diagnostic(
            level="error",
            code="permission_denied",
            message=f"Permission denied reading input file: {path}",
            hint="Check file read permissions and try again.",
        )
    except OSError as exc:
        return None, Diagnostic(
            level="error",
            code="io_error",
            message=f"Failed to read input file {path}: {exc.strerror or exc}",
        )

    if file_size == 0 or not header:
        return None, Diagnostic(
            level="error",
            code="empty_file",
            message=f"Input file is empty: {path}",
            hint="Provide a valid compiled ELF file.",
        )

    if len(header) < 16 or header[:4] != ELF_MAGIC:
        return None, Diagnostic(
            level="error",
            code="not_an_elf",
            message=f"Input file is not a valid ELF binary (missing ELF magic): {path}",
            hint="Provide an ELF file produced by a linker or compiler (e.g. `.elf` or Linux executable).",
        )

    ei_class = header[4]
    if ei_class not in (ELFCLASS32, ELFCLASS64):
        return None, Diagnostic(
            level="error",
            code="malformed_elf",
            message=f"Input ELF has invalid EI_CLASS value ({ei_class}): {path}",
            hint="The file may be corrupted or truncated.",
        )

    ei_data = header[5]
    if ei_data not in (ELFDATA2LSB, ELFDATA2MSB):
        return None, Diagnostic(
            level="error",
            code="malformed_elf",
            message=f"Input ELF has invalid EI_DATA (endianness) value ({ei_data}): {path}",
            hint="The file may be corrupted or truncated.",
        )

    required_size = MIN_EHDR_SIZE[ei_class]
    if len(header) < required_size or file_size < required_size:
        return None, Diagnostic(
            level="error",
            code="malformed_elf",
            message=(
                f"Input ELF header is truncated ({file_size} bytes; expected at least "
                f"{required_size} bytes for ELF{32 if ei_class == ELFCLASS32 else 64}): {path}"
            ),
            hint="The file may be incomplete or corrupted.",
        )

    endian_prefix = "<" if ei_data == ELFDATA2LSB else ">"
    e_type, e_machine = struct.unpack_from(f"{endian_prefix}HH", header, 16)

    preview = ElfHeaderPreview(
        file_size=file_size,
        elf_class="ELF32" if ei_class == ELFCLASS32 else "ELF64",
        endianness="little" if ei_data == ELFDATA2LSB else "big",
        elf_type_raw=e_type,
        machine_raw=e_machine,
    )
    return preview, None
