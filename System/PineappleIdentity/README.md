# Pineapple Identity Framework (PIF)

## Goal

Provide one system-wide identity policy for browsers running on Pineapple OS.
The default advertised operating-system name is **Pineapple OS**, not a generic
Linux distribution name, wherever the browser exposes a configurable platform
identity.

PIF is a browser identity and compatibility layer. It does not change kernel
identity, CPU/GPU information, hardware IDs, firmware tables, or network
fingerprints.

## Important browser boundary

There is no universal Linux setting that forces every browser and every website
to see an arbitrary operating-system name. Browsers independently expose several
surfaces, including:

- HTTP User-Agent
- User-Agent Client Hints (where supported)
- JavaScript navigator properties
- Browser-specific compatibility and feature APIs

Each browser therefore needs an adapter. A browser that does not support the
PIF adapter may continue to expose its native platform information. PIF must
never claim that system-wide coverage exists until the relevant adapters are
implemented and tested.

## Architecture

```
Pineapple OS
  |
  +-- Pineapple Identity Service (PIS)
  |     +-- system profile: pineapple
  |     +-- policy/configuration
  |
  +-- Browser adapters
        +-- Chromium-family adapter
        +-- Firefox adapter
        +-- WebKit adapter
```

The service should expose a small local read-only API (preferably D-Bus) that
returns the selected profile and its version. Browser adapters consume that
profile and apply only browser-supported identity settings.

## Default profile

- Profile ID: `pineapple`
- Display name: `Pineapple OS`
- Browser brand: `PineappleBrowser` when the browser is Pineapple Browser
- Platform tokens and Client Hints must be internally consistent.
- Do not advertise a macOS platform while exposing contradictory Pineapple
  browser metadata in normal operation.

## Compatibility testing

A separate, explicit local test profile may be provided for checking website
layout and compatibility. It must be opt-in, clearly labelled as a test mode,
and must not rotate identities unpredictably or be used to bypass authentication,
fraud checks, access controls, or service restrictions.

## Implementation status

This document defines the system-wide design. It is **not** a claim that the
service or all browser adapters already exist.

The existing `Apps/PineappleBrowser/identity.py` is currently a
Pineapple-Browser-local selector. It is not yet connected to a system service
and does not affect Firefox, Chromium, or other installed browsers.

## Required implementation work

1. Implement the PIS service and a versioned profile schema.
2. Add a D-Bus interface with strict input validation and read-only profile
   retrieval for browser processes.
3. Implement and test a Chromium adapter.
4. Implement and test a Firefox adapter.
5. Implement and test a WebKit adapter.
6. Add integration tests for HTTP headers, Client Hints, and JavaScript-visible
   browser properties in each supported browser.
7. Document unsupported surfaces and browser versions instead of claiming
   universal coverage.
