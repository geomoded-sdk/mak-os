# Pineapple Browser identity selector

`identity.py` is a small policy module for Pineapple Browser. It keeps the
operating-system identity separate from the browser's advertised compatibility
profile.

## Default behaviour

Without an explicit test-mode opt-in, `get_browser_identity()` always returns
the Pineapple profile.

## Compatibility test mode

Set `PINEAPPLE_IDENTITY_TEST_MODE=1` in the Pineapple Browser process to enable
a repeating 80-call cycle with exactly six macOS-shaped test-profile selections
and 74 Pineapple selections. The sequence is process-local and thread-safe.

This is for controlled compatibility testing. It is not a kernel identity
change, does not alter DMI/SMBIOS or hardware information, and does not affect
other browsers. A browser integration must apply the returned profile to its
own WebKit view before navigation; this module alone does not change WebKitGTK
or HTTP requests.

Do not use the test profile for authentication, fraud checks, access controls,
or to misrepresent the device to services. Keep the default Pineapple identity
for ordinary browsing.
