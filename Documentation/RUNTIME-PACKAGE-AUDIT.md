# Runtime package audit notes

This is a conservative cleanup of the live-image package list, not a claim that every component has been audited.

## Removed from the default live image
- `greetd`: redundant login manager while the image uses SDDM.
- `git`: development/source-control utility; not needed to run the desktop.
- `gnome-disk-utility`: optional standalone disk GUI; `udisks2` remains for disk/device integration.
- `wine` and `winetricks`: large optional Windows-compatibility stack, removed from the base image to reduce image size and install-time work.
- Explicit development and version-pinned multimedia package entries: build-only headers and ABI-version-pinned package names are not appropriate for the runtime list.

## Kept intentionally
- SDDM as the login manager.
- `udisks2`, `gvfs`, and archive tools for file-management integrations.
- GTK4, Wayland, XWayland and multimedia runtime libraries needed by the desktop apps.
- GnuPG and cryptographic libraries for signing/security integrations; their use should be reviewed as code features mature.

## Follow-up audit
- Verify runtime dependencies against all apps and systemd units before any further removals.
- Measure ISO size and idle RAM after the first successful build.
- Offer optional compatibility packages through the installer or Store instead of bundling heavyweight stacks in every ISO.
