# OpenRV Lab 0.1.0 --- Release Plan and Acceptance Criteria

**Release title:** RISC-V Binary Intelligence\
**Version:** 0.1.0\
**Status:** Completed (released in 0.1.0)\
**Release type:** Initial public milestone\
**Project:** OpenRV Lab

## 1. Release summary

OpenRV Lab 0.1.0 establishes the first useful foundation of the project:
a command-line toolkit for inspecting RISC-V ELF binaries, analyzing
available ISA information, and validating artifacts against explicit
target expectations.

The goal is to help developers answer practical questions about a binary
without requiring them to adopt a new compiler or runtime. The release
will use existing RISC-V toolchain utilities where appropriate and will
clearly distinguish file metadata, static analysis, and actual runtime
evidence.

This is an initial engineering release. It is not a formal hardware
conformance suite, a complete ISA decoder, or a production compiler/JIT.

## 2. Release objectives

By the end of this milestone, a user should be able to:

1.  Install OpenRV Lab in a documented Linux environment.
2.  Inspect a supported RISC-V ELF file.
3.  view key ELF metadata in terminal and JSON output.
4.  Review declared architecture attributes and statically inferred
    instruction usage where supported by installed tools.
5.  Validate a binary against a documented target profile.
6.  Understand which checks passed, failed, or could not be performed.
7.  Run the automated test suite and reproduce the documented demo.

## 3. Scope

### P0 --- Required for the milestone

#### 3.1 ELF inspection (`inspect`)

Inspect and report, where available:

-   ELF class (32-bit or 64-bit).
-   Endianness.
-   Machine architecture.
-   ABI and relevant ELF flags.
-   ELF type.
-   Sections and section sizes.
-   Program headers / segments.
-   Symbols and relocations when supported by the selected backend.
-   File size and useful size summaries.
-   Tool/backend used and its version.

The command must handle malformed files, non-ELF inputs, and missing
external tools with useful errors.

#### 3.2 ISA analysis (`isa`)

Report separately:

-   RISC-V architecture attributes declared in the ELF, when present and
    readable.
-   Base architecture and extensions represented by those attributes,
    using a documented parser and supported syntax.
-   Instruction mnemonics or extension-related instruction usage
    inferred from disassembly, where the selected disassembler supports
    the target.
-   Any metadata or decoding limitations.

Do not merge declared attributes and inferred instruction usage into a
single unqualified "supported ISA" statement.

#### 3.3 Target-profile validation (`validate`)

Provide a small, documented set of initial profiles or a clearly
documented profile format. A profile may express expectations such as:

-   Expected ELF class.
-   Expected machine architecture.
-   Expected ABI.
-   Required ISA attributes or extensions.
-   Disallowed or unexpected features where the evidence is sufficient.
-   Required external tools for selected checks.

Validation results should use clear statuses such as `pass`, `fail`, and
`unknown` / `not_checked`. Each result should identify the evidence and
rule that produced it.

A validation pass means the available checks found no conflict with the
selected profile. It must not be described as proof that the binary will
execute on a physical CPU.

### P1 --- Include if reliable within the milestone

#### 3.4 Benchmark runner (`bench`)

Provide a basic repeatable execution workflow for a user-supplied
workload, if implementation and testing can be completed safely.

Capture, where available:

-   Workload path or stable workload identifier.
-   Command and arguments (avoid recording secrets).
-   Number of warm-up runs and measured repetitions.
-   Timing samples and summary statistics.
-   Host or target identity.
-   Execution mode (native or QEMU).
-   Compiler and relevant tool versions when supplied or detectable.
-   Relevant environment metadata.
-   Exit status and execution errors.

Do not compare results across unlike environments without prominently
disclosing the differences. Avoid claiming a performance improvement
from a single noisy run.

#### 3.5 Report comparison (`compare`)

If implemented, compare saved JSON reports or binary metadata in a
predictable way. Clearly distinguish metadata changes from measured
performance changes. This feature may be deferred if it threatens the
quality of P0 functionality.

## 4. Proposed command interface

These examples are design targets; the final implementation may adjust
flags while preserving clear and consistent behavior.

``` bash
openrv --help
openrv --version

openrv inspect ./program.elf
openrv inspect ./program.elf --format json

openrv isa ./program.elf
openrv isa ./program.elf --format json

openrv validate ./program.elf --profile rv64gc
openrv validate ./program.elf --profile ./profiles/custom.json

openrv bench ./workload --warmup 3 --iterations 20
```

Every command must document its arguments, output, exit codes,
dependencies, and limitations.

## 5. JSON reporting requirements

JSON output is a public interface and should include a schema/version
field. A common envelope is recommended:

``` json
{
  "schema_version": "1.0",
  "openrv_version": "0.1.0",
  "command": "inspect",
  "input": {
    "path": "program.elf"
  },
  "status": "success",
  "data": {},
  "diagnostics": []
}
```

This is illustrative, not a final schema. The implementation must define
exact field names, types, nullability, and compatibility expectations in
documentation and tests.

Requirements:

-   Valid JSON on successful structured-output requests.
-   Stable field types.
-   Explicit `unknown` or absent values rather than invented defaults.
-   Diagnostics that identify missing tools or unsupported analysis.
-   No incidental terminal formatting in JSON output.
-   Tests that verify representative output and schema behavior.

## 6. Dependencies and supported environment

The first release should document a narrow, tested environment rather
than claiming universal compatibility.

Expected dependencies may include:

-   Python 3 (document the minimum supported version).
-   A supported ELF inspection/disassembly backend, such as LLVM
    utilities or GNU binutils.
-   QEMU only for workflows that explicitly use emulation.
-   pytest and development dependencies for contributors.

The installation documentation must state which tools are required,
optional, and how to verify that OpenRV Lab can find them.

Do not assume that every host has the same utility names, output
formats, or RISC-V target support. Tool discovery and error reporting
must be tested.

## 7. Test and validation plan

### Unit tests

-   ELF metadata parsing or backend-output parsing.
-   ISA attribute parsing.
-   Profile matching and validation status logic.
-   JSON serialization.
-   CLI argument handling and exit codes.

### Integration tests

-   Invoke supported external utilities using controlled fixtures.
-   Verify tool-not-found behavior.
-   Verify malformed and non-ELF input handling.
-   Verify RV32 and RV64 fixtures where the environment supports them.
-   Exercise QEMU only when available, and mark such tests
    appropriately.

### Regression tests

-   Preserve fixtures for bugs that have been fixed.
-   Test edge cases in architecture attributes and unsupported metadata.
-   Verify that output schema changes are intentional.

### Test safety

Tests must not execute arbitrary user-provided binaries. Any execution
test must use a known, project-controlled fixture and clearly documented
execution mode.

## 8. Demonstration workflow

The initial demo should be short and reproducible:

1.  Build or obtain a small RISC-V ELF test program using a documented
    cross-toolchain.
2.  Run `openrv inspect` and show the ELF metadata.
3.  Run `openrv isa` and show declared attributes separately from
    disassembly-derived observations.
4.  Run `openrv validate` against a documented profile.
5.  If QEMU support is included, run the controlled test program under
    QEMU and label the result as emulated execution.
6.  Save JSON output so another developer can reproduce or inspect it.

A small integer or vector-add example may be used, but vector
instructions must only be claimed when the test binary actually contains
them and the analysis backend can identify them.

## 9. Hardware validation

The Orange Pi RV2 is the first planned physical validation target.

Before publishing hardware results, record:

-   Exact board and CPU identification available from the system.
-   Operating system and kernel version.
-   Toolchain and utility versions.
-   Compiler flags and target triple.
-   Binary architecture attributes.
-   How CPU capabilities were determined.
-   Whether the test was native or emulated.

Do not infer optional ISA support from the board model alone. If the
board is not available during a release cycle, state that physical
validation is pending; do not imply that it was tested.

## 10. Documentation deliverables

The release is not complete without:

-   Installation and prerequisites.
-   Quick-start guide.
-   CLI reference for every shipped command.
-   Supported tools and versions.
-   Target-profile documentation.
-   JSON output schema and examples.
-   Testing instructions for contributors.
-   Known limitations and troubleshooting.
-   A reproducible demo.
-   Changelog and release notes.

## 11. Release acceptance checklist

The release candidate is ready only when all required items below are
satisfied.

### Functionality

-   [ ] `openrv --help` works and documents shipped commands.
-   [ ] `openrv --version` reports the release version.
-   [ ] ELF inspection works on documented fixtures.
-   [ ] ISA analysis clearly separates declared metadata from inferred
    instruction usage.
-   [ ] Profile validation reports pass/fail/unknown with reasons.
-   [ ] JSON output follows the documented schema.
-   [ ] Missing tools and malformed inputs produce actionable errors.
-   [ ] Any benchmark functionality shipped is repeatable enough for its
    documented purpose.

### Quality

-   [ ] Unit tests pass.
-   [ ] Integration tests pass in the documented CI environment.
-   [ ] RV32/RV64 fixtures are included where supported.
-   [ ] No known critical crash or unsafe command execution issue
    remains.
-   [ ] External tool invocations avoid unsafe shell concatenation.
-   [ ] CI is green for the release commit.

### Documentation and release process

-   [ ] Installation guide is tested from a clean environment.
-   [ ] CLI reference matches actual behavior.
-   [ ] Limitations are explicit.
-   [ ] Changelog is complete.
-   [ ] License and third-party notices are reviewed.
-   [ ] Release tag and source artifact are prepared.
-   [ ] Demo instructions are reproducible.

## 12. Explicitly deferred

Unless separately implemented and tested, the following are not part of
0.1.0:

-   A custom compiler or compiler backend.
-   A custom MLIR dialect or optimization pipeline.
-   Native JIT compilation or executable-memory management.
-   Dynamic instruction tracing or complete runtime profiling.
-   Formal ISA compliance or hardware certification.
-   Universal support for every RISC-V extension and ABI.
-   Automated hardware flashing or board provisioning.
-   Claims of performance superiority over GCC or LLVM.

## 13. Known limitations to disclose

The release notes must describe limitations that remain at publication
time. Expected areas to review include:

-   ELF metadata may be absent, incomplete, or toolchain-dependent.
-   Disassembly-based inference depends on backend support and correct
    decoding.
-   Static analysis cannot establish every runtime code path or CPU
    capability.
-   Target profiles may cover only a subset of extensions and ABI rules.
-   QEMU behavior does not guarantee identical physical-hardware
    behavior.
-   Benchmark results vary with thermal state, frequency scaling,
    background load, memory, and environment.

Only list a limitation as resolved when a test or documented capability
demonstrates that it is resolved.

## 14. Suggested release notes template

``` markdown
# OpenRV Lab 0.1.0 — RISC-V Binary Intelligence

## Highlights
- ...

## Features
- ...

## Installation
- ...

## Tested environments
- ...

## Examples
- ...

## Known limitations
- ...

## Breaking changes
- None / ...

## Contributors
- ...

## Checksums
- ...
```

## 15. Post-release priorities

After 0.1.0, prioritize feedback based on real user workflows:

1.  Fix correctness and usability issues in ELF and ISA analysis.
2.  Improve profile coverage and explainability.
3.  Add fixtures from additional toolchains and RISC-V systems.
4.  Improve benchmark reproducibility and report comparison.
5.  Evaluate LLVM/MLIR integration only where it solves a demonstrated
    problem.
6.  Build contributor documentation and maintain a healthy issue
    backlog.

## 16. Release principle

The success of 0.1.0 is not measured by the number of features
announced. It is measured by whether an independent RISC-V developer can
install the toolkit, inspect a real binary, understand the evidence and
limitations in its report, reproduce the workflow, and identify a useful
next contribution.
