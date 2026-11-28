# makOS performance and boot budget

This project prioritizes a responsive desktop on modest hardware. The current live-image build is a runtime image, not a development environment.

## Current changes in the CI-hardening branch

- The ISO package list no longer explicitly installs build tools or development headers.
- Version-pinned multimedia development packages were removed from the live package list; runtime applications should rely on their declared package dependencies.
- The local AI daemon is not automatically started in the live session. It remains available for manual start when needed, avoiding background work when the user is not using AI.
- ISO binary staging is strict. Rust components must compile and the expected executable files must exist before the image is assembled. Errors are no longer hidden by stderr redirection or converted into successful warnings.

## Keep the system lean

- Prefer on-demand services and applications over always-running daemons.
- Keep the default session to the compositor, shell, dock, essential controls, and notification service.
- Avoid duplicate desktop stacks and heavy development packages in the runtime image.
- Keep hardware-specific and optional integrations behind settings or explicit startup.
- Measure idle RAM, login time, application launch time, and image size on the target machine before adding optimization claims.

## Acceptance checks

A build is not considered successful unless all required desktop binaries are staged, the ISO is generated, ISO contents are inspected, and BIOS/UEFI boot tests complete. CI should expose build logs instead of silently continuing after failures.

No numerical memory or boot-time target is claimed until measurements are recorded.
