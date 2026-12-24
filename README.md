# HSLL-OS

HSLL-OS is the contract and orchestration foundation for the user's HSLL cloud system.

## Binding deployment rule

**HYBRID, DEVICE-SPECIFIC ARCHITECTURE.** The HSLL cloud remains the owner-controlled coordination and security plane. A separately enrolled Pixel-side integration may provide supported device observations only after explicit OS permission, purpose-bound owner consent, per-device capability discovery, and security review. Prefer local processing; send only minimized, approved outputs to the cloud. Do not modify Google's proprietary Pixel AI or bypass Android controls.

Cloud-only provider APIs and user-selected exports remain supported. If a source has no supported, authorized path, report it as unavailable; never invent or simulate a live feed. Camera and microphone are separate, default-off capabilities with visible indicators and an immediate stop control.

## Repository status

The original `HSLL_OS.ipynb` is preserved as historical research. It contains 1,128 cells (601 code cells) and five stored execution errors:
- Cell 2: syntax error.
- Cells 13 and 22: bullet characters embedded in code.
- Cell 14: `add_corridor_event` is undefined.
- Cell 160: unsupported `CoreAxiom` constructor argument `CREATOR_PRIORITY_MANDATE`.

Do not execute the notebook as a production runtime. Migrate reusable, reviewed logic into importable modules and cover it with tests before retiring any notebook material.

## Current implementation

- `hsll_os/contracts.py`: strict consent and cloud-observation data contracts.
- `tests/test_contracts.py`: synthetic tests for tenant/provider/scope isolation, revocation, expiry, provenance timestamps, invalid values, and local-device rejection.

Run tests with Python 3.12 or newer:

```sh
python -m unittest discover -s tests -v
```

Cryptographic key custody, encryption-at-rest, identity verification, durable audit, and production persistence must use the HSE cloud runtime. This repository does not implement custom cryptography or connect to devices. Any future device adapter must be separate, permissioned, capability-discovered, provenance-preserving, and independently validated before use.
