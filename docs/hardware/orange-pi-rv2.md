# Orange Pi RV2 — Hardware Validation Status

**Physical validation status:** **Pending** (not yet tested on physical hardware)

No Orange Pi RV2 board output or native execution logs were available in the environment where OpenRV Lab 0.1.0 was built and tested. In accordance with OpenRV Lab's engineering principles (*evidence over claims*), this release does **not** claim physical validation or hardware ISA support on the Orange Pi RV2.

## Planned validation checklist

Before publishing Orange Pi RV2 results, capture and record from the physical unit:

- [ ] Exact board revision and CPU identification (e.g. `lscpu`, `/proc/cpuinfo`, `uname -a`).
- [ ] Operating system distribution, release, and Linux kernel version.
- [ ] Installed toolchain and backend utility versions (`gcc --version`, `readelf --version`, `objdump --version`, LLVM versions if used).
- [ ] Compiler flags and target triple used to build test binaries.
- [ ] `openrv inspect`, `openrv isa`, and `openrv validate` JSON reports captured directly on the board.
- [ ] Authoritative method used to observe CPU extensions (e.g. kernel `isa` string / `hwprobe` output).
- [ ] Clear label distinguishing **native execution** from cross-compilation or QEMU emulation.

Do not infer optional RISC-V extensions from the board name or marketing materials alone.
