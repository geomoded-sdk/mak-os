# Pineapple OS performance and build targets

This project prioritizes a responsive desktop on modest hardware. Runtime images should not include build environments.

## CI-hardening changes in this branch

- Build scripts fail when required binaries are missing rather than publishing incomplete stages.
- Build tools and development headers are removed from the default runtime package list where confirmed unnecessary.
- The local AI daemon is not automatically started in the live session, reducing idle resource use.
- CI is being extended for both x86-64 (Intel/AMD) and experimental ARM64.

## Keep the runtime lean

- Prefer on-demand services and applications over always-running daemons.
- Keep default startup to compositor, shell, dock, essential controls, and notifications.
- Avoid duplicate display/login managers and unnecessary development packages.
- Consider large compatibility stacks (Wine/Winetricks, Android compatibility, etc.) optional packages or installation choices rather than core runtime.
- Verify dependencies before removing them; measure idle RAM, boot time, launch time, and image size instead of inventing performance claims.

## Architecture status

- **amd64/x86-64:** main supported target; Intel and AMD share this architecture. OEM-X custom kernel and boot path are x86-specific.
- **arm64/aarch64:** experimental ISO target. The current target uses distribution kernel and standard live/EFI boot path. OEM-X kernel integration, custom EFI loader, hardware-specific modules, and boot validation remain porting work.

## Acceptance checks

A target is not considered complete until required binaries are staged, ISO is generated, ISO contents inspected, and firmware boot tests completed for that architecture. CI should expose logs and fail on incomplete builds.
