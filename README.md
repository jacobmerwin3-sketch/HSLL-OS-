# HSLL-OS

HSLL-OS is the consent and provenance contract foundation for the hybrid HSLL system.

## Deployment boundary

HSLL uses an owner-controlled cloud plane plus individually enrolled device adapters. Device-side integration is permitted only through supported Android/Pixel APIs, explicit OS permissions, device-bound enrollment, purpose-specific HSLL grants, and revocation. Local processing is preferred; only approved, minimized observations may sync to cloud.

Cloud providers remain cloud integrations. No private Android APIs, permission bypass, covert collection, ambient camera/microphone capture, or remote rewriting of protected Pixel components is permitted. Camera and microphone are outside the initial observation categories and must remain separate, foreground-only, default-off capabilities if later implemented.

## Contract modules

- `hsll_os/contracts.py`: strict cloud observations plus a separate enrolled-device observation contract.
- `tests/test_contracts.py`: synthetic tests for cloud grants, device binding, scope, purpose, category, expiry, revocation, timestamp skew, value validation and replay-ID rejection.

The device contract validates metadata and authorization claims only. It does not prove Android permissions, authenticate a device, read Health Connect, or provide durable replay protection. Production services must verify device credentials and OS permission state, then atomically persist/check event IDs in a durable store.

## Health Connect integration

Health Connect stores records on-device and exposes them to apps through user-granted, record-specific permissions. Request only the record types required by enabled features, re-check permissions before reads, preserve source app and timestamps, and show an honest empty state when no records are returned. Cumulative values such as steps should use aggregation to avoid double counting.

## Repository status

The original `HSLL_OS.ipynb` is preserved as historical research and is not a production runtime. This repository does not connect to devices or provide production cryptographic key custody, identity verification, durable audit, or encrypted persistence. Those belong in the HSE cloud runtime.

Run tests with Python 3.12 or newer:

```sh
python -m unittest discover -s tests -v
```

Passing synthetic tests is not evidence of a live Pixel connection or deployment.
