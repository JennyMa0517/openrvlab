# QEMU `riscv64` Emulated Validation

**Execution mode:** **Emulated** (`qemu-riscv64` and `qemu-system-riscv64` 10.2.1) — **NOT physical hardware**.  
**Physical Orange Pi RV2 validation:** **Pending** (see [orange-pi-rv2.md](orange-pi-rv2.md)).

## Host environment

- OS / Kernel: `Linux dmacs-234217 7.0.0-27-generic x86_64 GNU/Linux`
- Host Python (`.venv`): `Python 3.14.4`
- QEMU user-mode: `qemu-riscv64 version 10.2.1 (Debian 1:10.2.1+ds-1ubuntu3.1)`
- QEMU system-mode: `QEMU emulator version 10.2.1 (Debian 1:10.2.1+ds-1ubuntu3.1)`
- Host cross-tools: `riscv64-linux-gnu-readelf` / `riscv64-linux-gnu-objdump` (GNU Binutils `2.46`), `riscv64-linux-gnu-gcc 15.2.0`

## 1. User-mode check (`qemu-riscv64`)

| Target binary | Command | Result |
|---|---|---|
| `tests/fixtures/rv64gc.elf` | `qemu-riscv64 tests/fixtures/rv64gc.elf` | Exit `139` (SIGSEGV). Expected: this is a minimal `-nostdlib` static-analysis fixture whose `_start` returns via `ret` without invoking a Linux `exit` syscall. |
| Temporary standard Linux `rv64gc` C program (`printf("add_mul=%d\n", 6 * 7 + 42)`) | `qemu-riscv64 -L /usr/riscv64-linux-gnu <bin>` | Printed `add_mul=84`, exit `0` (**emulated user-mode**). |

## 2. System-mode DQIB `riscv64-virt` guest (`qemu-system-riscv64`)

A **copy** of the DQIB `riscv64-virt` image was booted headlessly from the gitignored `.vm/dqib_riscv64-virt/` directory (the original in `~/Downloads/` was not modified) using QEMU 10.2.1's bundled OpenSBI and direct `-kernel`/`-initrd` boot:

```bash
qemu-system-riscv64 \
  -machine virt -cpu rv64 -smp 2 -m 2G \
  -device virtio-blk-device,drive=hd \
  -drive file=.vm/dqib_riscv64-virt/image.qcow2,if=none,id=hd \
  -device virtio-net-device,netdev=net \
  -netdev user,id=net,hostfwd=tcp:127.0.0.1:2222-:22 \
  -kernel .vm/dqib_riscv64-virt/kernel \
  -initrd .vm/dqib_riscv64-virt/initrd \
  -object rng-random,filename=/dev/urandom,id=rng \
  -device virtio-rng-device,rng=rng \
  -nographic -serial file:.vm/console.log -monitor none \
  -append "root=LABEL=rootfs console=ttyS0"
```

> **Note:** `/usr/lib/u-boot/qemu-riscv64_smode/uboot.elf` was not installed on the host, and `/usr/lib/riscv64-linux-gnu/opensbi/generic/fw_jump.elf` overlapped `mrom.reset` under QEMU 10.2.1; omitting `-bios` used QEMU's bundled OpenSBI cleanly.

### Guest details (emulated by QEMU, NOT physical silicon)

- `uname -a`: `Linux debian 6.18.5+deb14-riscv64 #1 SMP PREEMPT Debian 6.18.5-1 (2026-01-16) riscv64 GNU/Linux`
- OS: `Debian GNU/Linux forky/sid` (`VERSION_CODENAME=forky`)
- CPUs: 2 emulated harts (`rv64`, `mmu: sv57`, `mvendorid`/`marchid`/`mimpid`: `0x0`)
- Guest `/proc/cpuinfo` ISA string (QEMU-emulated): `rv64imafdch_zicbom_zicbop_zicboz_ziccrse_zicntr_zicsr_zifencei_zihintntl_zihintpause_zihpm_zaamo_zalrsc_zawrs_zfa_zca_zcd_zba_zbb_zbc_zbs_sstc_svadu_svvptc`
- Preinstalled tools checked: `python3`, `pip3`, `pytest`, `readelf`, `objdump`, `llvm-readelf`, `llvm-objdump`, `gcc` were **not installed** in the minimal DQIB image.

### In-guest setup & native execution (emulated `riscv64` VM)

- `apt-get update` inside the guest received `403 Forbidden` from `http://deb.debian.org/debian unstable InRelease` (HTML block page), while the host reached `https://deb.debian.org/debian` normally.
- Resolved the minimal 23-package dependency closure (`12.7 MiB`, zero base-system upgrades) for `python3`, `python3-pytest`, and `binutils` against the official Debian `unstable` `Packages.xz` indexes on the host, verified every SHA-256 checksum, transferred the `.deb` files over SSH to the copied DQIB image, and installed them cleanly with `dpkg -i`.
- Installed guest toolchain versions:
  - `Python 3.14.11`
  - `pytest 9.1.1`
  - `GNU readelf (GNU Binutils for Debian) 2.47.50.20261212`
  - `GNU objdump (GNU Binutils for Debian) 2.47.50.20261212`
- Transferred the repository (excluding `.venv/`, `.git/`, and `.vm/`) to `/tmp/openrvlab` and ran with `PYTHONPATH=/tmp/openrvlab/src`:

| Command (inside `riscv64` guest) | Result |
|---|---|
| `pytest -v` | **`100 passed in 20.74s`** (unit, integration, and regression suites; `0` failed, `0` skipped) |
| `python3 -m openrv --version` | `0.1.0` (exit `0`) |
| `python3 -m openrv --help` | Printed full CLI usage and built-in profiles (exit `0`) |
| `python3 -m openrv inspect tests/fixtures/rv64gc.elf` | `success` (exit `0`), backend `GNU readelf (GNU Binutils for Debian) 2.47.50.20261212` |
| `python3 -m openrv isa tests/fixtures/rv64gc.elf` | `success` (exit `0`), declared `rv64i` + `i, m, a, f, d, c, zicsr, zifencei, zmmul, zaamo, zalrsc, zca, zcd`; observed `9` insns (`3` 16-bit, `6` 32-bit, `0` anomalies, hints `I, C, M`) |
| `python3 -m openrv validate tests/fixtures/rv64gc.elf --profile rv64gc` | `PASS (15 pass, 0 fail, 0 unknown, 0 not_checked)` (exit `0`) |
| `python3 -m openrv validate tests/fixtures/rv64gc.elf --profile rv32imac --format json` | `validation_failed` (`9 pass, 5 fail, 0 unknown, 0 not_checked`), exit `1` |
| `python3 -m openrv inspect /bin/ls --format json` | `success` (exit `0`), `ELF64`, `lp64d`, `153` symbols, `350` relocations |
| `python3 -m openrv isa /bin/ls --format json` | `success` (exit `0`), declared `rv64i`; observed `25442` insns (`0` anomalies), hints `C, D, F, I, M, Zicsr` |
| `python3 -m openrv validate /bin/ls --profile rv64gc` | `PASS (15 pass, 0 fail, 0 unknown, 0 not_checked)` (exit `0`) |

- Note: `test_integration_llvm_backend_when_isolated_on_path` passed (returns early when `llvm-readelf`/`llvm-objdump` are not installed in the guest).
- Cleaned up `/tmp/openrvlab` and `/tmp/val_fail.json` and powered off the guest cleanly (`poweroff -f`, QEMU exit `0`).

## 3. Analysis of real Debian `riscv64` guest binary (`/bin/ls`)

`/bin/ls` (`138168` bytes, `DYN` PIE `rv64gc`/`lp64d`) was copied from the booted Debian `riscv64` guest to `.vm/guest-ls.elf` (gitignored) and analyzed on the host with `rvkit` (originally invoked as `openrv` prior to the CLI command rename):

| Command | Result |
|---|---|
| `rvkit inspect .vm/guest-ls.elf` | `success` (exit `0`) — `ELF64`, little-endian, `RISC-V`, `DYN`, `lp64d`, `28` sections, `11` segments, `153` symbols, `350` relocations. |
| `rvkit isa .vm/guest-ls.elf` | `success` (exit `0`) — declared `rv64i` (`i, m, a, f, d, c, zicsr, zifencei, zmmul, zaamo, zalrsc`); static disassembly decoded `25442` insns (`13250` 16-bit, `12192` 32-bit, `0` decode anomalies), inferred hints `I, C, M, F, D, Zicsr`. |
| `rvkit validate .vm/guest-ls.elf --profile rv64gc` | `PASS` (exit `0`) — `15 pass, 0 fail, 0 unknown, 0 not_checked`. |

### Bug discovered and fixed

Inspecting `.vm/guest-ls.elf` caught a real bug in `openrv.core.tools.parse_version_output()`: GNU binutils `--version` output prints the version on line 1 (`GNU readelf (GNU Binutils for Ubuntu) 2.46`) without the literal word `"version"`, so the parser previously fell through to the GPL license line.

Fixed in commit `f7e4dd7` with unit and regression tests (`100 passed in 1.51s`).

## Limitations & next steps

- All checks above are **emulated (`qemu-riscv64` / `qemu-system-riscv64`)** and do not establish physical CPU behavior.
- In-guest LLVM backend (`llvm-readelf`/`llvm-objdump`) testing was not executed inside the DQIB VM (only GNU Binutils `2.47.50.20261212` was installed in the guest; LLVM `23.1.8` parity is tested on the `x86_64` host).
- Physical **Orange Pi RV2** validation remains **pending**.
