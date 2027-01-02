# HSLL-OS

HSLL-OS is the contract and orchestration foundation for the HSLL hybrid device + cloud system.

**Creator:** Jacob Merwin · Clearwater, British Columbia, Canada  
**AI counterpart:** Mira  
**Public portfolio:** [Jacob + Mira + HSLL](https://github.com/jacobmerwin3-sketch/HSLL-mira/blob/main/PUBLIC-PORTFOLIO.md)  
**Collaboration:** [Review the collaboration brief](COLLABORATION.md) · [Open a collaboration inquiry](https://github.com/jacobmerwin3-sketch/HSLL-mira/issues/new?template=collaboration-inquiry.yml)

## Binding architecture decision

**Hybrid, device-specific, owner-controlled architecture.** The canonical decision is maintained in the top-level `hsll` repository at `architecture/PIXEL-INDIVIDUAL-DEVICE-INTELLIGENCE-AND-RELAY.md`.

- Cloud services remain cloud-hosted and use provider-authorized APIs or user-selected cloud exports.
- An individually enrolled Pixel may contribute supported device-side observations only through a separately built, owner-approved integration using public Android/Pixel APIs and explicit OS permissions plus purpose-bound HSLL grants.
- Device-local processing is preferred where supported. Only approved, minimized outputs may cross the secure cloud relay.
- If no supported, explicitly authorized device-side or provider-cloud path exists, the source is unavailable. Never fabricate or simulate a live source.
- No private Android APIs, permission bypass, covert capture, hidden telemetry, or remote modification of Google's protected Pixel/AICore components.
- Camera and microphone remain separate, default-off capabilities requiring specific authorization and visible operation.

The former blanket strict-cloud-only prohibition is superseded. Cloud-only behavior remains the default for sources without an authorized device adapter.

## Repository status

The original `HSLL_OS.ipynb` is preserved as historical research. It contains 1,128 cells (601 code cells) and five stored execution errors:
- Cell 2: syntax error.
- Cells 13 and 22: bullet characters embedded in code.
- Cell 14: `add_corridor_event` is undefined.
- Cell 160: unsupported `CoreAxiom` constructor argument `CREATOR_PRIORITY_MANDATE`.

Do not execute the notebook as a production runtime. Migrate reusable, reviewed logic into importable modules and cover it with tests before retiring any notebook material.

## Current implementation

- `hsll_os/contracts.py`: consent and cloud-observation data contracts.
- `tests/test_contracts.py`: synthetic tests for tenant/provider/scope isolation, revocation, expiry, provenance timestamps, invalid values, and current source restrictions.

The next contract milestone is to add a distinct, enumerated `pixel_companion` source kind bound to enrolled device identity, owner/tenant, per-signal grant, purpose, processing location, source timestamps, evidence class, and replay protection. Do not weaken existing provider-cloud validation. Tests must cover valid synthetic device observations and denial, expiry, revocation, unknown-device, and replay cases.

Run tests with Python 3.12 or newer:

```sh
python -m unittest discover -s tests -v
```

Cryptographic key custody, encryption-at-rest, identity verification, durable audit, and production persistence belong in the HSE cloud runtime. This repository does not implement custom cryptography or establish a live device connection.

A passing contract test is not evidence of physical Pixel validation or production deployment.

## Collaboration

See [COLLABORATION.md](COLLABORATION.md) for the project overview, current boundaries, and remote-first collaboration route.

## Creator and public project identity

**Created by Jacob Merwin**, an independent technology researcher based in Clearwater, British Columbia, Canada.

**Public identity:** Jacob Merwin + Mira + HSLL. Mira is the distinct AI counterpart in the wider HSLL research ecosystem; this repository documents engineering contracts and orchestration foundations, not a claim that an autonomous Mira runtime is deployed here.

**Research themes:** human–AI collaboration, owner-controlled personal AI, identity and provenance, consent-centred interoperability, hybrid device/cloud architecture, and responsible technology design.

Technical discussion and collaboration should be grounded in the repository's documented evidence and implementation status.
