# Pineapple Identity Framework (PIF)

PIF centralizes the operating-system branding profile consumed by Pineapple
browser integrations. Version 1 provides a local Unix-socket service and a
small Python client.

## Honest identity boundary

PIF reports the display name **Pineapple OS** and browser brand **Pineapple**.
It preserves `os_family=linux` and `platform_token=Linux`, because OEM-X is
Linux-derived and this version does not implement a new browser platform ABI.
Changing `/etc/os-release` alone cannot force every browser or website to use
a custom platform name.

## Components

- `pif_service.py`: local read-only profile service.
- `pif_client.py`: client helper for browser adapters.
- `profile.example.json`: schema-1 profile.
- `pineapple-identity.service`: systemd unit template.

## Install (Debian-family build image)

Copy the service and client to `/usr/lib/pineapple-identity/`, copy the unit
to `/etc/systemd/system/`, and optionally copy the example profile to
`/etc/pineapple-identity/profile.json`. Then run:

```sh
sudo systemctl daemon-reload
sudo systemctl enable --now pineapple-identity.service
```

The service uses only Python's standard library. Its socket is
`/run/pineapple-identity/pif.sock`. Requests are the single line
`GET_PROFILE`; responses are JSON.

## Browser integration status

The service does not magically change arbitrary browsers. Each browser needs
an adapter that reads PIF and maps supported fields to its own supported
branding interfaces. Chromium, Firefox and WebKit adapters are separate
engineering tasks and must be integration-tested per browser/version.
Do not claim universal coverage until those tests pass.

PIF v1 deliberately does not rotate identities, impersonate macOS, or override
hardware/device signals. The existing Pineapple Browser selector remains a
separate component until it is migrated to this service.
