# Changelog

All notable changes to OpenRV Lab are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-28

### Added
- Package scaffolding (`pyproject.toml`, Python >=3.10, `openrv` console script entry point, zero runtime dependencies beyond stdlib).
- Core layer: shared diagnostics, backend tool metadata, v1.0 JSON envelope builder, safe subprocess runner (`shell=False`, argument arrays only, timeouts), backend discovery (`riscv64-linux-gnu-*`, `riscv32-linux-gnu-*`, `riscv64-unknown-elf-*`, `riscv32-unknown-elf-*`, `llvm-*`, generic GNU binutils), and lightweight ELF header pre-validation.
- `openrv inspect <file.elf> [--format text|json]` command reporting ELF header metadata, ABI/flags, sections, program headers/segments, symbols, relocations, size summaries, and backend version info.
- `openrv isa <file.elf> [--format text|json]` command reporting declared `.riscv.attributes` (`Tag_RISCV_arch`) strictly separately from static disassembly observations (mnemonics, 16-bit vs 32-bit counts, decoding anomalies, conservative extension hints).
- `openrv validate <file.elf> --profile <name-or-path.json> [--format text|json]` command with bundled `rv64gc` and `rv32imac` target profiles, custom JSON profile loading, and per-rule `pass`/`fail`/`unknown`/`not_checked` evaluation with evidence.
- Versioned JSON formatter (ANSI-free, `schema_version: "1.0"`) and human-readable terminal formatter.
- Unit, integration, and regression test suites using controlled RV64GC/RV32IMAC ELF fixtures and captured GNU/LLVM tool outputs.
- Documentation for installation, CLI reference, JSON schema, and Orange Pi RV2 hardware validation status (marked pending).
- GitHub Actions CI workflow running `pytest` on Linux.

### Deferred
- `openrv bench` and `openrv compare` commands.
- LLVM/MLIR compiler integrations, interpreters, and native JIT research code.
- Physical hardware validation on Orange Pi RV2 (pending board access).
