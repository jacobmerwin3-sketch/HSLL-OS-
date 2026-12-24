# HSLL Identity and Male/Female Differentiation

Status: architecture specification committed to this repository; implementation/deployment status must be verified separately.

## Requirement
Support clear differentiation between the self-identified categories **man** and **woman** across identity-aware features. These are first-class selectable values, not values inferred by a model. Also support "another identity", "self-describe", and "prefer not to say" so the system does not force a false classification.

## Canonical identity record
Store identity fields separately:
- gender_identity: optional user-selected value (man, woman, another_identity, self_describe, prefer_not_to_say)
- gender_identity_label: optional user-authored label when self_describe is selected
- pronouns: optional user-selected/custom value, independent of gender_identity
- sex_related_attributes: separate, optional, purpose-specific fields; never derive from gender_identity
- updated_at and provenance: user-entered / user-confirmed, with change history only where needed

## Recognition and classification rules
1. A person's gender identity may be set only by that person or by an explicitly authorized representative acting with their consent.
2. Never infer, predict, or classify gender identity from face, body, gait, name, voice, camera, audio, biometrics, medical data, or other behavioral signals.
3. If a feature genuinely needs a male/female demographic distinction, use only an explicit, current, user-confirmed field and disclose the purpose.
4. Unknown, unset, or declined values remain unknown. Do not guess or silently default.
5. Users can edit, clear, export, and restrict access to identity data.
6. Keep identity data private by default, minimize retention, encrypt in transit/at rest, audit access, and enforce purpose-bound permissions.
7. Never use gender identity as a proxy for anatomy, physiology, eligibility, capability, or risk. Any biological/clinical calculation must use the specific relevant measurement or separately consented attribute.

## System integration
- HSLL core: canonical identity contract and access policy.
- Mira: use the person's chosen identity and pronouns in language and personalization; do not assign identity to a person based on appearance.
- Digital twin/avatar: render only from user-selected presentation settings; keep presentation separate from identity.
- Bio-energy bridge: do not derive gender from sensor streams; use only explicit user-provided fields when justified.
- Analytics: aggregate only with a legitimate purpose, sufficient cohort size, and privacy protections; include unknown/declined categories and avoid misleading binary assumptions.
- Pixel/device bridge: synchronize only through explicit OS/user permissions and authenticated, encrypted channels; no background camera/microphone gender recognition.

## Acceptance tests
- Man and woman can be selected and persist consistently across authorized HSLL components.
- Pronouns can differ from gender_identity and can be independently changed.
- Unset/declined/other values never become man or woman by inference.
- Camera, microphone, face, voice, and sensor inputs cannot write or override gender_identity.
- Unauthorized components cannot read identity fields.
- User edits propagate only to authorized connected components and can be revoked.

This document defines the target contract. It does not claim that application code, a running service, a Pixel device, or production data has already been changed. Each repository must implement, test, review, and deploy the contract through its normal release process.
