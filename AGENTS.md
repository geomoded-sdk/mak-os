# Agent instructions for Pineapple OS

## Project identity
- The operating system and product name is **Pineapple OS**.
- `mak-os` is only the GitHub repository name. Never rebrand the OS as makOS.
- Preserve Pineapple OS branding in `os-release`, README, installer, boot UI, package metadata, service names, and user-visible strings unless the maintainer explicitly asks otherwise.
- Internal legacy names such as `pineapple*` are intentional project namespaces; do not mass-rename them just for cosmetic reasons.

## Work style
- Make focused, complete changes. Avoid leaving TODO stubs, placeholder files, half-written scripts, or dead build steps.
- Inspect callers, packaging, service units, CI, and architecture assumptions before removing files or dependencies.
- Remove only confirmed unused or duplicate items. For uncertain dependencies, verify with references, package metadata, or build/test results first.
- Keep changes on a working branch and do not merge to `main` without explicit maintainer approval.
- Report what was changed, what tests actually passed, and what remains unverified. Never claim an ISO or boot test passed unless the logs confirm it.

## Build targets
- Primary architecture: `amd64` / `x86_64`, covering Intel and AMD CPUs.
- Experimental secondary architecture: `arm64` / `aarch64`.
- ARM64 is not yet a full OEM-X kernel port. Until its architecture-specific OEM-X components and bootloader are ported, ARM builds use the distribution's ARM64 kernel and standard EFI/live-build boot path; label the target experimental and document the limitation.
- Keep architecture-specific package names, kernel config, bootloader, compiler target, and output artifact names explicit.
- CI should build and validate the x86-64 target and attempt ARM64 on native ARM runners where available. Do not pretend x86 kernel/EFI artifacts are portable to ARM.

## Quality gates
- Use fail-fast behavior for required build steps and preserve useful logs.
- Run shell syntax, Python tests, Rust checks, kernel checks, ISO structure validation, and boot tests where the environment supports them.
- Do not silently skip missing required binaries or accept incomplete ISO staging.
- Prefer smaller runtime dependency sets; build tools belong in CI/build environments, not the installed/live runtime.
- Before removing a package or service, verify it is not required by an application, desktop session, installer, or compatibility feature. Optional heavy compatibility tools should be clearly separated from the core image.

## Product direction
- Aim for an integrated, lightweight, polished desktop experience with Pineapple OS-specific UI and defaults.
- Keep technical compatibility and diagnostics truthful. Branding can be custom, but do not falsely describe the underlying kernel or compatibility layer.
