# Browser adapters

PIF detects the connecting process and returns a consistent Pineapple OS brand
profile. Detection is not the same as controlling browser-exposed APIs.
Each browser integration must consume PIF and use supported extension/build
interfaces. Do not patch browser binaries or claim a browser is integrated
until its own tests pass.

## Detection families

- Chromium family: Chromium, Chrome, Brave, Vivaldi, Opera.
- Firefox family: Firefox and compatible derivatives.
- WebKit family: WebKitGTK-based browsers such as GNOME Web.
- Other: receives the base profile; no adapter is assumed.

## Adapter contract

A browser adapter calls `pif_client.get_profile()` and may use:
- `os_name` for Pineapple OS branding in browser UI and diagnostics;
- `browser_brand` for Pineapple integration labels;
- `detected_browser` to select the correct adapter.

The real platform family remains `linux` and `platform_token` remains
`Linux` in PIF v1. Do not rewrite platform APIs or HTTP headers to conceal
the underlying platform from websites. Browser APIs and website-visible
metadata must remain truthful and internally consistent.

## Status

The service-side process detection is implemented. Browser-side adapters for
Chromium, Firefox and WebKit are not yet implemented in this repository.
