"""Consent and provenance contracts for HSLL cloud and enrolled Pixel sources.

These contracts validate records; they do not access Android, sensors, Health
Connect, camera, microphone, or external networks. Device identity verification,
durable replay protection, encryption, and persistence belong to the HSE runtime.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any


CLOUD_SOURCE_KINDS = frozenset({"provider_cloud_api", "user_cloud_export"})
DEVICE_SOURCE_KINDS = frozenset({"pixel_companion"})
EVIDENCE_CLASSES = frozenset({"measured", "reported", "inferred", "simulated", "unknown"})
FRESHNESS_CLASSES = frozenset({"current", "recent", "historical", "stale", "unknown"})
DEVICE_DATA_CATEGORIES = frozenset({
    "health_activity", "battery", "connectivity", "environmental", "external_device",
})
MAX_VALUE_BYTES = 4096
MAX_CLOCK_SKEW = timedelta(minutes=2)


class ContractError(ValueError):
    """Input violates an HSLL contract or consent boundary."""


def _aware_utc(value: datetime, field: str) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ContractError(f"{field} must include a timezone")
    return value.astimezone(timezone.utc)


def _validate_value(value: Any) -> None:
    try:
        encoded = json.dumps(value, allow_nan=False, separators=(",", ":"))
    except (TypeError, ValueError):
        raise ContractError("value must be finite JSON-compatible data") from None
    if len(encoded.encode("utf-8")) > MAX_VALUE_BYTES:
        raise ContractError(f"observation value exceeds {MAX_VALUE_BYTES} bytes")


def _required(*values: str) -> None:
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise ContractError("required string field is missing")


@dataclass(frozen=True)
class ConsentGrant:
    grant_id: str
    tenant_id: str
    owner_subject: str
    provider: str
    scopes: frozenset[str]
    purposes: frozenset[str]
    data_categories: frozenset[str]
    expires_at: datetime
    status: str = "active"

    def __post_init__(self) -> None:
        _required(self.grant_id, self.tenant_id, self.owner_subject, self.provider)
        if self.status not in {"active", "revoked", "expired"}:
            raise ContractError("invalid consent status")
        _aware_utc(self.expires_at, "expires_at")


@dataclass(frozen=True)
class CloudObservation:
    event_id: str
    tenant_id: str
    provider: str
    source: str
    source_kind: str
    metric: str
    unit: str
    value: Any
    observed_at: datetime
    retrieved_at: datetime
    evidence_class: str
    freshness: str
    grant_id: str
    purpose: str
    data_category: str

    def __post_init__(self) -> None:
        _required(self.event_id, self.tenant_id, self.provider, self.source, self.metric,
                  self.unit, self.grant_id, self.purpose, self.data_category)
        if self.source_kind not in CLOUD_SOURCE_KINDS:
            raise ContractError("cloud observation requires an approved cloud source")
        if self.evidence_class not in EVIDENCE_CLASSES:
            raise ContractError("invalid evidence class")
        if self.freshness not in FRESHNESS_CLASSES:
            raise ContractError("invalid freshness class")
        observed = _aware_utc(self.observed_at, "observed_at")
        retrieved = _aware_utc(self.retrieved_at, "retrieved_at")
        if observed > retrieved:
            raise ContractError("observed_at cannot be after retrieved_at")
        _validate_value(self.value)


def authorize_observation(
    grant: ConsentGrant,
    observation: CloudObservation,
    *,
    now: datetime | None = None,
) -> None:
    """Raise ContractError unless a live grant covers this exact cloud observation."""
    current = _aware_utc(now or datetime.now(timezone.utc), "now")
    expiry = _aware_utc(grant.expires_at, "grant.expires_at")
    if grant.status != "active" or expiry <= current:
        raise ContractError("consent is revoked or expired")
    if observation.tenant_id != grant.tenant_id:
        raise ContractError("tenant mismatch")
    if observation.provider != grant.provider:
        raise ContractError("provider mismatch")
    if observation.grant_id != grant.grant_id:
        raise ContractError("grant ID mismatch")
    if observation.purpose not in grant.purposes:
        raise ContractError("purpose is not consented")
    if observation.data_category not in grant.data_categories:
        raise ContractError("data category is not consented")
    if "observations:write" not in grant.scopes:
        raise ContractError("observation write scope is not consented")


@dataclass(frozen=True)
class DeviceConsentGrant:
    """A per-device, per-purpose grant; not proof that Android permission exists."""
    grant_id: str
    tenant_id: str
    owner_subject: str
    device_id: str
    scopes: frozenset[str]
    purposes: frozenset[str]
    data_categories: frozenset[str]
    expires_at: datetime
    status: str = "active"

    def __post_init__(self) -> None:
        _required(self.grant_id, self.tenant_id, self.owner_subject, self.device_id)
        if self.status not in {"active", "revoked", "expired"}:
            raise ContractError("invalid device consent status")
        if not self.data_categories or not self.data_categories <= DEVICE_DATA_CATEGORIES:
            raise ContractError("device grant contains unsupported data categories")
        _aware_utc(self.expires_at, "expires_at")


@dataclass(frozen=True)
class DeviceObservation:
    """Minimized observation returned by an enrolled HSLL Pixel companion."""
    event_id: str
    tenant_id: str
    device_id: str
    source: str
    source_kind: str
    metric: str
    unit: str
    value: Any
    observed_at: datetime
    received_at: datetime
    evidence_class: str
    freshness: str
    grant_id: str
    purpose: str
    data_category: str
    processing_location: str = "device"

    def __post_init__(self) -> None:
        _required(self.event_id, self.tenant_id, self.device_id, self.source,
                  self.metric, self.unit, self.grant_id, self.purpose, self.data_category)
        if self.source_kind not in DEVICE_SOURCE_KINDS:
            raise ContractError("device observation requires an approved companion source")
        if self.data_category not in DEVICE_DATA_CATEGORIES:
            raise ContractError("unsupported device data category")
        if self.evidence_class not in EVIDENCE_CLASSES:
            raise ContractError("invalid evidence class")
        if self.freshness not in FRESHNESS_CLASSES:
            raise ContractError("invalid freshness class")
        if self.processing_location not in {"device", "cloud"}:
            raise ContractError("invalid processing location")
        observed = _aware_utc(self.observed_at, "observed_at")
        received = _aware_utc(self.received_at, "received_at")
        if observed > received + MAX_CLOCK_SKEW:
            raise ContractError("observed_at exceeds allowed clock skew")
        if self.value is None:
            raise ContractError("unavailable values must be omitted, not encoded as null")
        _validate_value(self.value)


def authorize_device_observation(
    grant: DeviceConsentGrant,
    observation: DeviceObservation,
    *,
    now: datetime | None = None,
    seen_event_ids: frozenset[str] = frozenset(),
) -> None:
    """Validate grant binding and reject duplicate IDs supplied by the durable store.

    The caller must atomically persist/check event IDs; this pure function alone
    is not a durable anti-replay system and does not authenticate the device.
    """
    current = _aware_utc(now or datetime.now(timezone.utc), "now")
    expiry = _aware_utc(grant.expires_at, "grant.expires_at")
    if grant.status != "active" or expiry <= current:
        raise ContractError("device consent is revoked or expired")
    if observation.event_id in seen_event_ids:
        raise ContractError("replayed observation ID")
    if observation.tenant_id != grant.tenant_id:
        raise ContractError("tenant mismatch")
    if observation.device_id != grant.device_id:
        raise ContractError("device identity mismatch")
    if observation.grant_id != grant.grant_id:
        raise ContractError("grant ID mismatch")
    if observation.purpose not in grant.purposes:
        raise ContractError("purpose is not consented")
    if observation.data_category not in grant.data_categories:
        raise ContractError("data category is not consented")
    if "observations:write" not in grant.scopes:
        raise ContractError("device observation write scope is not consented")
