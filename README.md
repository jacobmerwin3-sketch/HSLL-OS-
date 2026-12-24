# HSLL-OS

HSLL-OS is the contract and orchestration foundation for the user's hybrid, local-first HSLL system.

## Binding architecture rule

**Hybrid, device-specific, local-first intelligence with secure HSLL cloud coordination.** Each enrolled device must expose only its discovered, supported capabilities under explicit owner grants. Prefer local processing for authorized device observations; send only purpose-minimized, approved outputs to HSLL cloud. Cloud-provider ingestion remains supported where appropriate.

The architecture does not authorize automatic installation, private Android APIs, permission bypass, hidden collection, or remote modification of Google's protected Pixel AI components. Camera and microphone remain separate, default-off, user-started capabilities with visible OS indicators and a stop control. Unsupported or unauthorized sources must be marked unavailable, never fabricated.

See [HSLL Hybrid Local-First Architecture Decision](architecture/HSLL-HYBRID-LOCAL-FIRST-DECISION.md).

## Repository status

The original `HSLL_OS.ipynb` is preserved as historical research. It contains 1,128 cells (601 code cells) and five stored execution errors:
- Cell 2: syntax error.
- Cells 13 and 22: bullet characters embedded in code.
- Cell 14: `add_corridor_event` is undefined.
- Cell 160: unsupported `CoreAxiom` constructor argument `CREATOR_PRIORITY_MANDATE`.

Do not execute the notebook as a production runtime. Migrate reusable, reviewed logic into importable modules and cover it with tests before retiring any notebook material.

## Current implementation

- `hsll_os/contracts.py`: consent, device-enrollment, cloud and device-observation data contracts.
- `tests/test_contracts.py`: synthetic tests for tenant/provider/scope isolation, revocation, expiry, provenance timestamps, invalid values, and device grant, capability, provenance and revocation validation.

Run tests with Python 3.12 or newer:

```sh
python -m unittest discover -s tests -v
```

Cryptographic key custody, encryption-at-rest, identity verification, durable audit, and production persistence must use the HSE cloud runtime. This repository does not implement custom cryptography or connect to devices.
