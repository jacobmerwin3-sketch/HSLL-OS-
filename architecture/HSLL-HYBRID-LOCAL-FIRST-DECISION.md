# HSLL Hybrid Local-First Architecture Decision

**Status:** Proposed for review; owner-confirmed direction, not yet merged or deployed.
**Decision:** Hybrid, device-specific, local-first intelligence with secure HSLL cloud coordination.
**Scope:** Heartcore, Soulprint, Living Legend, Mira, HSE, HSLL-OS, Pixel integrations, and the connected repositories.

## Governing principles

1. **Owner authority:** Heartcore is the authority for identity, purpose, grants, retention, export, and revocation.
2. **Individual-device intelligence:** Each enrolled device has its own capability inventory, OS/API constraints, identity, grants, and health status. Never assume two devices expose the same capabilities.
3. **Local-first processing:** Where supported and explicitly authorized, process personal observations on the originating device. Keep raw or high-sensitivity data local by default; send only purpose-minimized outputs approved for sync.
4. **Secure cloud coordination:** HSLL cloud provides cross-device coordination, durable owner-controlled history, approved provider integrations, model orchestration, backup, and recovery. Cloud is not a covert sensor path.
5. **Pixel boundary:** Integrate around documented Android/Pixel APIs and supported SDKs. Do not claim remote control of, or modification to, Google's proprietary Pixel AI, Gemini Nano, or protected system components.
6. **Consent and visibility:** Permissions are granular, purpose-bound, time-bounded, revocable, and visible. Camera and microphone are separate, default-off, user-started capabilities with OS indicators and a clear stop control; no covert or ambient capture.
7. **Evidence integrity:** Every observation records source/device/provider, category, units, observed and retrieved timestamps, processing location, evidence class (measured, reported, inferred, simulated, unknown), freshness, and validation status.
8. **Fail closed:** Missing permission, unsupported API, expired/revoked grant, failed authentication, replay, invalid provenance, or unavailable provider means reject or mark unavailable—not fabricate data or silently fall back to a broader scope.
9. **HSE protection:** Use reviewed cryptographic primitives, authenticated encryption, managed key custody, rotation/revocation, tenant isolation, durable anti-replay, and auditable access. Experimental HNH/HSE concepts are not production cryptography.
10. **Device independence:** Soulprint identity and authorized history must survive loss or replacement of any one device. A device is an endpoint, not the root of trust.
11. **Safe self-update:** Automated agents may inspect, propose, test, benchmark, and stage changes. Releases must be signed, tested, observable, and rollback-capable. Production promotion, sensitive permission expansion, and device installation require explicit owner approval.
12. **Truthful status:** Distinguish designed, implemented, unit-tested, CI-verified, provider-connected, physically device-tested, staged, and production-deployed states. Never call a feed live without a recent authenticated observation.

## Data flow

- Device/provider -> capability and grant check -> local processing where available -> provenance envelope -> HSE protection -> minimized authorized cloud sync.
- Cloud provider -> OAuth/provider verification -> purpose and scope check -> provenance validation -> HSE-protected storage.
- Mira/AI agent -> minimum-necessary approved context -> authenticated, scoped task -> signed response -> policy validation -> owner-visible result.
- Revocation -> deny future reads/writes, invalidate endpoint grants, rotate affected credentials/keys as required, and preserve deletion/audit semantics.

## Required source states

Use explicit states such as `not_configured`, `permission_required`, `authorized_no_data`, `connected`, `stale`, `unavailable_on_device`, `unsupported`, `expired`, `revoked`, and `error`. A state of `connected` requires a verified authenticated response; a live measurement requires an actual validated observation.

## Repository responsibilities

- **hsll:** canonical system map, architecture decision, cross-repository requirements, release index.
- **HSLL-OS:** schemas/contracts for identity, grants, device enrollment, observation provenance, policy evaluation, and conformance tests.
- **HSLL-mira:** user-facing Mira experience and the optional, separately signed Pixel companion implementation around supported Android APIs.
- **HSLL-OmniSphere:** cloud runtime, HSE enforcement, tenant-isolated persistence, provider adapters, sync, audit, backup, and orchestration.
- **HSLL-mira-bridge:** authenticated agent/provider message relay, minimized context exchange, consent enforcement, durable replay defense, and signed receipts.

## Acceptance gates

- Contract tests cover authorized and denied paths, expiry/revocation, tenant/device binding, replay, provenance, source states, and data minimization.
- Android tests cover runtime permissions, visible foreground operation where required, stop/revoke behavior, process restart, battery/thermal impact, and physical-device capability discovery.
- Cloud tests cover authenticated provider ingestion, tenant isolation, encryption/key lifecycle, audit, retention/deletion, backup/restore, and outage handling.
- Agent tests cover recipient identity, scope/purpose, signature, expiry, replay, tampering, provider failure, and minimum-necessary context.
- CI passes on the exact candidate commits; independent security review precedes production.
- No deployment, device connection, or personal data flow is claimed until independently verified.

## Migration rule

This decision supersedes conflicting strict-cloud-only deployment statements for authorized device-side HSLL integrations. It does **not** require every feature to run locally or authorize a device companion automatically. Cloud-only provider integrations remain valid. Any source without a supported, authorized device or provider path remains unavailable. Existing code and open pull requests must be reconciled by review; do not silently merge conflicting drafts or delete historical research.
