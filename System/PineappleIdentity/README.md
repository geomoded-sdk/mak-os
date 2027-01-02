# Pineapple Identity Framework (PIF)

PIF is a local identity-branding service for Pineapple OS. It detects the
connecting process over a Unix-domain socket using Linux peer credentials and
returns a versioned Pineapple profile.

## Implemented

- Local Unix-domain socket service.
- Detection of Chromium-family, Firefox-family and WebKit-family processes.
- Read-only JSON profile client.
- Browser-family branding dispatcher for browser-owned UI/diagnostics.
- Profile validation, systemd unit, installation script and offline tests.

## Identity boundary

PIF brands the operating system as **Pineapple OS** and the integration as
**Pineapple**. PIF v1 keeps `os_family=linux` and `platform_token=Linux`
because those fields describe the actual kernel/platform family. The display
brand is Pineapple; the platform token is not overwritten.

The dispatcher selects the browser family and supplies branding metadata to
integrated browser code. It does not rewrite website-visible platform APIs,
HTTP headers, or JavaScript properties. Each browser requires a native
integration to consume PIF. See [BROWSER_ADAPTERS.md](BROWSER_ADAPTERS.md).

## Install

Run from this directory on a Pineapple OS image:

```sh
sudo ./install.sh
```

For staged image builds, use `DESTDIR=/path/to/rootfs ./install.sh`.
The service socket is `/run/pineapple-identity/pif.sock`. Clients send
`GET_PROFILE` and receive one JSON response.

## Tests

```sh
python3 -m unittest discover -s System/PineappleIdentity -p 'test_*.py'
```

## Remaining browser work

The service detects browser families, but complete native integrations for
Chromium, Firefox and WebKit are still required before their browser UI can
consume the branding dispatcher automatically. PIF does not claim that
websites see Pineapple as a platform. That would require browser-specific
support and careful consistency with the real platform information.
