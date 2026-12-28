# OpenRV Lab 0.1.0 — RISC-V Binary Intelligence

## Highlights
- First public engineering milestone of OpenRV Lab, packaged as the `openrv` Python CLI toolkit with zero third-party runtime dependencies.
- Strictly separates declared RISC-V ELF architecture attributes (`.riscv.attributes`) from statically observed disassembly instruction usage.
- Provides target-profile validation (`rv64gc`, `rv32imac`, and custom JSON profiles) with explicit `pass`, `fail`, `unknown`, and `not_checked` statuses and evidence.
- Exposes a clean, ANSI-free, versioned JSON output envelope (`schema_version: "1.0"`) across all structured commands.

## Features
- `openrv --help` and `openrv --version` (`0.1.0`).
- `openrv inspect <file.elf> [--format text|json]`: ELF class, endianness, machine architecture, ABI & flags, type, entry point, sections, program headers/segments, symbols, relocations, size summaries, and backend tool/version info.
- `openrv isa <file.elf> [--format text|json]`: Separate reporting of `declared_attributes` (`Tag_RISCV_arch`, stack alignment, structured extensions) and `observed_disassembly` (decoded instruction counts, 16-bit vs 32-bit encoding counts, decoding anomalies, mnemonic counts, conservative extension hints).
- `openrv validate <file.elf> --profile <name-or-path.json> [--format text|json]`: Rule-by-rule evaluation against built-in (`rv64gc`, `rv32imac`) or custom JSON profiles, with an explicit physical-CPU disclaimer.
- Safe external tool discovery and execution (`subprocess.run([...], shell=False, capture_output=True, text=True, timeout=...)`) supporting both GNU binutils and LLVM utilities.

## Installation
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Requires at least one external ELF/disassembly backend on `PATH` (e.g. `sudo apt install binutils-riscv64-linux-gnu` or `sudo apt install llvm`). See [docs/getting-started/install.md](docs/getting-started/install.md).

## Tested environments
- Linux (`x86_64`), Python 3.14.4, pytest 9.2.0
- GNU Binutils for Ubuntu 2.46 (`riscv64-linux-gnu-readelf`, `riscv64-linux-gnu-objdump`)
- Homebrew LLVM 23.1.8 (`llvm-readelf`, `llvm-objdump`)
- Fixtures compiled with `riscv64-linux-gnu-gcc 15.2.0` (RV64GC) and `riscv64-unknown-elf-gcc 14.2.0` (RV32IMAC)
- Emulated RISC-V validation (`qemu-riscv64` / `qemu-system-riscv64` 10.2.1 with DQIB Debian `forky/sid` `6.18.5+deb14-riscv64`, `Python 3.14.11`, `pytest 9.1.1`, `GNU Binutils 2.47.50.20261212`): full suite passed natively in-guest (`100 passed in 20.74s`), and `inspect`/`isa`/`validate` succeeded on both `tests/fixtures/rv64gc.elf` and guest `/bin/ls` (`rv64gc` pass). See [docs/hardware/qemu-riscv64-validation.md](docs/hardware/qemu-riscv64-validation.md).
- Physical Orange Pi RV2 validation: **Pending** (board not available in this environment)

## Examples
```bash
openrv inspect tests/fixtures/rv64gc.elf
openrv isa tests/fixtures/rv64gc.elf --format json
openrv validate tests/fixtures/rv64gc.elf --profile rv64gc
openrv validate tests/fixtures/rv64gc.elf --profile rv32imac --format json
```

## Known limitations
- ELF architecture attributes reflect toolchain metadata and may be absent, stripped, or incomplete; they do not prove physical CPU support.
- Disassembly-derived instruction usage is static evidence only, not a runtime instruction trace, and depends on backend decoding support.
- Target profiles in v0.1.0 cover a focused initial subset (`rv64gc`, `rv32imac`); custom JSON profiles are supported for additional rules.
- A validation `pass` means available checks found no conflict with the selected profile — it does **not** guarantee execution on a physical CPU.
- `bench`, `compare`, and LLVM/MLIR/JIT components are intentionally deferred to future releases.
- Physical validation on Orange Pi RV2 is pending.

## Breaking changes
- None (initial release).

## Contributors
- OpenRV Lab contributors

## Checksums
- Release artifacts and checksums will be generated when a release tag and source/wheel distribution are published.
