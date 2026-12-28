"""Orchestrator for `openrv isa` keeping declared and observed evidence separate."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from openrv.core.elf_check import validate_elf_file
from openrv.core.models import (
    STATUS_ERROR,
    STATUS_SUCCESS,
    Diagnostic,
    build_envelope,
)
from openrv.core.runner import run_tool
from openrv.core.tools import discover_tool, missing_tool_diagnostic
from openrv.isa.attributes import parse_readelf_arch_attributes
from openrv.isa.disassembly import parse_disassembly

STATIC_DISASSEMBLY_LIMITATION = (
    "Disassembly-derived instruction usage is static evidence only. It is not a "
    "dynamic instruction trace and may omit runtime-generated code or unseen paths."
)
DECLARED_ATTR_LIMITATION = (
    "Declared RISC-V ELF attributes record metadata written by the toolchain; "
    "they do not prove that a physical CPU supports every listed extension."
)


def analyze_isa(
    path: str | Path,
    *,
    search_path: str | None = None,
    timeout: float = 30.0,
) -> dict[str, Any]:
    """Analyze a RISC-V ELF binary's declared ISA attributes and static disassembly."""
    input_str = str(path)
    elf_path = Path(path)
    diagnostics: list[Diagnostic] = []

    preview, err_diag = validate_elf_file(elf_path)
    if err_diag is not None or preview is None:
        return build_envelope(
            command="isa",
            input_path=input_str,
            status=STATUS_ERROR,
            data={},
            diagnostics=[err_diag] if err_diag is not None else [],
        )

    readelf = discover_tool("readelf", search_path=search_path)
    objdump = discover_tool("objdump", search_path=search_path)

    if readelf is None and objdump is None:
        return build_envelope(
            command="isa",
            input_path=input_str,
            status=STATUS_ERROR,
            data={},
            diagnostics=[
                missing_tool_diagnostic("readelf"),
                missing_tool_diagnostic("objdump"),
            ],
        )

    declared: dict[str, Any] = {
        "source": "elf_riscv_attributes",
        "available": False,
        "present": None,
        "stack_align_bytes": None,
        "unaligned_access": None,
        "arch_raw": None,
        "parsed_arch": None,
    }

    if readelf is None:
        missing = missing_tool_diagnostic("readelf")
        diagnostics.append(
            Diagnostic(
                level="warning",
                code="readelf_not_found",
                message=missing.message,
                hint=missing.hint,
            )
        )
    else:
        attr_res = run_tool([readelf.path, "-A", str(elf_path)], timeout=timeout)
        if attr_res.ok:
            parsed_attrs = parse_readelf_arch_attributes(attr_res.stdout)
            declared = {
                "source": "elf_riscv_attributes",
                "available": True,
                **parsed_attrs,
            }
            if not parsed_attrs["present"]:
                diagnostics.append(
                    Diagnostic(
                        level="warning",
                        code="missing_riscv_attributes",
                        message="No RISC-V architecture attributes (.riscv.attributes) were found in the ELF.",
                        hint="Some toolchains or stripped/non-RISC-V binaries omit .riscv.attributes.",
                    )
                )
            elif parsed_attrs["parsed_arch"] is not None:
                for err_msg in parsed_attrs["parsed_arch"]["errors"]:
                    diagnostics.append(
                        Diagnostic(
                            level="warning",
                            code="arch_attribute_parse_error",
                            message=err_msg,
                        )
                    )
                for warn_msg in parsed_attrs["parsed_arch"]["warnings"]:
                    diagnostics.append(
                        Diagnostic(
                            level="info",
                            code="arch_attribute_note",
                            message=warn_msg,
                        )
                    )
        else:
            detail = attr_res.error or attr_res.stderr.strip() or f"exit code {attr_res.returncode}"
            diagnostics.append(
                Diagnostic(
                    level="warning",
                    code="arch_attributes_unavailable",
                    message=f"'{readelf.name} -A' failed: {detail}",
                )
            )

    observed: dict[str, Any] = {
        "source": "static_disassembly",
        "available": False,
        "total_decoded_instructions": None,
        "unique_mnemonic_count": None,
        "compressed_16bit_count": None,
        "uncompressed_32bit_count": None,
        "decode_anomaly_count": None,
        "mnemonics": None,
        "inferred_extension_hints": None,
        "inferred_extension_names": None,
        "unclassified_mnemonics": None,
    }

    if objdump is None:
        missing = missing_tool_diagnostic("objdump")
        diagnostics.append(
            Diagnostic(
                level="warning",
                code="objdump_not_found",
                message=missing.message,
                hint=missing.hint,
            )
        )
    else:
        dis_res = run_tool([objdump.path, "-d", str(elf_path)], timeout=timeout)
        if dis_res.ok:
            parsed_dis = parse_disassembly(dis_res.stdout)
            observed = {
                "source": "static_disassembly",
                "available": True,
                **parsed_dis,
            }
            if parsed_dis["total_decoded_instructions"] == 0:
                diagnostics.append(
                    Diagnostic(
                        level="warning",
                        code="no_instructions_decoded",
                        message="Disassembly produced zero decoded instructions.",
                        hint="Verify the ELF contains executable sections and that objdump supports the target.",
                    )
                )
            if parsed_dis["decode_anomaly_count"] > 0:
                diagnostics.append(
                    Diagnostic(
                        level="warning",
                        code="disassembly_decode_anomalies",
                        message=(
                            f"Encountered {parsed_dis['decode_anomaly_count']} undecoded or "
                            "data-directive entries during disassembly."
                        ),
                    )
                )
        else:
            detail = dis_res.error or dis_res.stderr.strip() or f"exit code {dis_res.returncode}"
            diagnostics.append(
                Diagnostic(
                    level="warning",
                    code="disassembly_unavailable",
                    message=f"'{objdump.name} -d' failed: {detail}",
                    hint="Ensure an objdump build with RISC-V target support is installed.",
                )
            )

    data: dict[str, Any] = {
        "backend": {
            "readelf": readelf.to_dict() if readelf is not None else None,
            "objdump": objdump.to_dict() if objdump is not None else None,
        },
        "declared_attributes": declared,
        "observed_disassembly": observed,
        "limitations": [
            DECLARED_ATTR_LIMITATION,
            STATIC_DISASSEMBLY_LIMITATION,
        ],
    }

    return build_envelope(
        command="isa",
        input_path=input_str,
        status=STATUS_SUCCESS,
        data=data,
        diagnostics=diagnostics,
    )
