"""External binary-analysis backend discovery and version capture."""

from __future__ import annotations

import shutil
from collections.abc import Sequence
from typing import Literal

from openrv.core.models import BackendTool, Diagnostic
from openrv.core.runner import run_tool

ToolRole = Literal["readelf", "objdump"]

TOOL_CANDIDATES: dict[ToolRole, tuple[str, ...]] = {
    "readelf": (
        "riscv64-linux-gnu-readelf",
        "riscv32-linux-gnu-readelf",
        "riscv64-unknown-elf-readelf",
        "riscv32-unknown-elf-readelf",
        "llvm-readelf",
        "readelf",
    ),
    "objdump": (
        "riscv64-linux-gnu-objdump",
        "riscv32-linux-gnu-objdump",
        "riscv64-unknown-elf-objdump",
        "riscv32-unknown-elf-objdump",
        "llvm-objdump",
        "objdump",
    ),
}

INSTALL_HINTS: dict[ToolRole, str] = {
    "readelf": (
        "Install RISC-V GNU binutils (e.g. `sudo apt install binutils-riscv64-linux-gnu`) "
        "or LLVM (`sudo apt install llvm`), and ensure the tool is on PATH."
    ),
    "objdump": (
        "Install RISC-V GNU binutils (e.g. `sudo apt install binutils-riscv64-linux-gnu`) "
        "or LLVM (`sudo apt install llvm`), and ensure the tool is on PATH."
    ),
}


def parse_version_output(text: str) -> str | None:
    """Extract a concise single-line tool version from `--version` output."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return None
    for line in lines:
        low = line.lower()
        if any(skip in low for skip in ("copyright", "license", "free software", "warranty")):
            continue
        if low.startswith("gnu ") or "llvm version" in low:
            return line
    for line in lines:
        low = line.lower()
        if any(skip in low for skip in ("copyright", "license", "free software", "warranty")):
            continue
        if "version" in low:
            return line
    return lines[0]


def detect_tool_flavor(tool_name: str) -> Literal["gnu", "llvm"]:
    """Infer whether a discovered binary belongs to LLVM or GNU binutils."""
    return "llvm" if "llvm" in tool_name.lower() else "gnu"


def probe_tool_version(path: str, timeout: float = 5.0) -> str | None:
    """Query a tool's `--version` output safely, returning None on failure."""
    result = run_tool([path, "--version"], timeout=timeout)
    if not result.ok:
        return None
    combined = result.stdout or result.stderr
    return parse_version_output(combined)


def discover_tool(
    role: ToolRole,
    *,
    candidates: Sequence[str] | None = None,
    search_path: str | None = None,
    timeout: float = 5.0,
) -> BackendTool | None:
    """Discover the first available backend tool matching ``role``.

    If ``search_path`` is explicitly ``""`` (empty string), discovery returns
    ``None`` without falling back to the process environment's ``PATH``.
    """
    if role not in TOOL_CANDIDATES:
        raise ValueError(f"unsupported tool role: {role}")

    if search_path is not None and search_path == "":
        return None

    names = tuple(candidates) if candidates is not None else TOOL_CANDIDATES[role]
    for name in names:
        resolved = shutil.which(name, path=search_path)
        if resolved is None:
            continue
        version = probe_tool_version(resolved, timeout=timeout)
        return BackendTool(
            role=role,
            name=name,
            path=resolved,
            flavor=detect_tool_flavor(name),
            version=version,
        )
    return None


def discover_all_backends(
    *,
    search_path: str | None = None,
    timeout: float = 5.0,
) -> dict[ToolRole, BackendTool | None]:
    """Discover all supported backend tool roles."""
    return {
        "readelf": discover_tool("readelf", search_path=search_path, timeout=timeout),
        "objdump": discover_tool("objdump", search_path=search_path, timeout=timeout),
    }


def missing_tool_diagnostic(role: ToolRole) -> Diagnostic:
    """Create an actionable diagnostic when a required backend tool is absent."""
    candidates = ", ".join(TOOL_CANDIDATES[role])
    return Diagnostic(
        level="error",
        code="tool_not_found",
        message=f"No compatible '{role}' backend tool found on PATH (tried: {candidates}).",
        hint=INSTALL_HINTS[role],
    )
