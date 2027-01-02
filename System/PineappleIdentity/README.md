# Pineapple Identity Framework (PIF)

PIF is a local identity-branding service for Pineapple OS. It detects the
connecting browser process on Linux using Unix socket peer credentials and
returns a versioned Pineapple profile.

## What is implemented

- Local Unix-domain socket service.
- Process detection for Chromium-family, Firefox-family and WebKit-family
  clients, with an `other` fallback.
- JSON profile response through `pif_client.py`.
- Profile validation and systemd service unit.
- Basic offline tests in `test_pif.py`.

## Identity boundary

The profile brands the operating system as **Pineapple OS** and the browser
integration as **Pineapple**. PIF v1 retains `os_family=linux` and
`platform_token=Linux`, which describe the actual kernel/platform family.
The Pineapple brand is not a replacement for the underlying platform token.

Process detection does not itself change browser APIs, HTTP headers, or
JavaScript properties. Each browser needs an adapter built into that browser
or an officially supported extension/policy interface. The adapter contract
and current status are in [BROWSER_ADAPTERS.md](BROWSER_ADAPTERS.md).

## Install

For a Debian-family image, install `pif_service.py` and `pif_client.py` in
`/usr/lib/pineapple-identity/`, install the unit file in
`/etc/systemd/system/`, and place the profile at
`/etc/pineapple-identity/profile.json` if overriding defaults. Then run:

```sh
sudo systemctl daemon-reload
sudo systemctl enable --now pineapple-identity.service
```

The service socket is `/run/pineapple-identity/pif.sock`. A client sends
`GET_PROFILE` and receives one JSON response. The socket exposes only profile
metadata; it does not provide a general command interface.

## Tests

Run:

```sh
python3 -m unittest discover -s System/PineappleIdentity -p 'test_*.py'
```

## Not yet implemented

The Chromium, Firefox and WebKit browser-side adapters are not present yet.
Therefore PIF can detect those browser processes and return the Pineapple
profile, but it cannot yet make every browser expose Pineapple branding to
websites. Do not claim universal browser coverage until adapters and
browser-version integration tests exist.
