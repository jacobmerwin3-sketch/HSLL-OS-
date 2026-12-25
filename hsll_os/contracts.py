"""Strict cloud-only HSLL observation and consent contracts.

This module validates metadata and provider-supplied values. It does not access
Android, sensors, camera, microphone, Health Connect, or external networks.
Cryptographic storage and identity verification belong to the HSE cloud runtime.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


CLOUD_SOURCE_KINDS = frozenset({"provider_cloud_api", "user_cloud_export"})
EVIDENCE_CLASSES = frozenset({"measured", "reported", "inferred", "simulated", "unknown"})
FRESHNESS_CLASSES = frozenset({"current", "recent", "historical", "stale", "unknown"})


class ContractError(ValueError):
    """Input violates an HSLL contract or consent boundary."""


def _aware_utc(value: datetime, field: str) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ContractError(f"{field} must include a timezone")
    return value.astimezone(timezone.utc)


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
        for name in ("grant_id", "tenant_id", "owner_subject", "provider"):
            if not getattr(self, name).strip():
                raise ContractError(f"{name} is required")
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
        for name in ("event_id", "tenant_id", "provider", "source", "metric", "unit",
                     "grant_id", "purpose", "data_category"):
            if not getattr(self, name).strip():
                raise ContractError(f"{name} is required")
        if self.source_kind not in CLOUD_SOURCE_KINDS:
            raise ContractError("strict cloud-only policy rejects device-local sources")
        if self.evidence_class not in EVIDENCE_CLASSES:
            raise ContractError("invalid evidence class")
        if self.freshness not in FRESHNESS_CLASSES:
            raise ContractError("invalid freshness class")
        observed = _aware_utc(self.observed_at, "observed_at")
        retrieved = _aware_utc(self.retrieved_at, "retrieved_at")
        if observed > retrieved:
            raise ContractError("observed_at cannot be after retrieved_at")
        try:
            encoded = json.dumps(self.value, allow_nan=False, separators=(",", ":"))
        except (TypeError, ValueError):
            raise ContractError("value must be finite JSON-compatible data") from None
        if len(encoded.encode("utf-8")) > 4096:
            raise ContractError("observation value exceeds 4096 bytes")


def authorize_observation(
    grant: ConsentGrant,
    observation: CloudObservation,
    *,
    now: datetime | None = None,
) -> None:
    """Raise ContractError unless a live grant covers this exact observation."""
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


# Hybrid device-side contract. This is metadata validation only; it does not
# read Android APIs, authenticate a device, persist nonces, or establish a live feed.
PIXEL_COMPANION_SOURCE_KIND = "pixel_companion"
DEVICE_PROCESSING_LOCATIONS = frozenset({"device_local", "cloud_minimized"})


@dataclass(frozen=True)
class DeviceConsentGrant:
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
        for name in ("grant_id", "tenant_id", "owner_subject", "device_id"):
            if not getattr(self, name).strip():
                raise ContractError(f"{name} is required")
        if self.status not in {"active", "revoked", "expired"}:
            raise ContractError("invalid device consent status")
        _aware_utc(self.expires_at, "expires_at")


@dataclass(frozen=True)
class PixelCompanionObservation:
    event_id: str
    tenant_id: str
    owner_subject: str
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
    processing_location: str
    nonce: str

    def __post_init__(self) -> None:
        for name in ("event_id", "tenant_id", "owner_subject", "device_id", "source",
                     "metric", "unit", "grant_id", "purpose", "data_category", "nonce"):
            if not getattr(self, name).strip():
                raise ContractError(f"{name} is required")
        if self.source_kind != PIXEL_COMPANION_SOURCE_KIND:
            raise ContractError("device observation must use pixel_companion source kind")
        if self.evidence_class not in EVIDENCE_CLASSES:
            raise ContractError("invalid evidence class")
        if self.freshness not in FRESHNESS_CLASSES:
            raise ContractError("invalid freshness class")
        if self.processing_location not in DEVICE_PROCESSING_LOCATIONS:
            raise ContractError("invalid device processing location")
        observed = _aware_utc(self.observed_at, "observed_at")
        received = _aware_utc(self.received_at, "received_at")
        if observed > received:
            raise ContractError("observed_at cannot be after received_at")
        try:
            encoded = json.dumps(self.value, allow_nan=False, separators=(",", ":"))
        except (TypeError, ValueError):
            raise ContractError("value must be finite JSON-compatible data") from None
        if len(encoded.encode("utf-8")) > 4096:
            raise ContractError("observation value exceeds 4096 bytes")


def authorize_pixel_observation(
    grant: DeviceConsentGrant,
    observation: PixelCompanionObservation,
    *,
    now: datetime | None = None,
) -> None:
    """Validate owner/device/purpose scope; transport auth and durable replay checks remain separate."""
    current = _aware_utc(now or datetime.now(timezone.utc), "now")
    expiry = _aware_utc(grant.expires_at, "grant.expires_at")
    if grant.status != "active" or expiry <= current:
        raise ContractError("device consent is revoked or expired")
    if observation.tenant_id != grant.tenant_id:
        raise ContractError("tenant mismatch")
    if observation.owner_subject != grant.owner_subject:
        raise ContractError("owner mismatch")
    if observation.device_id != grant.device_id:
        raise ContractError("device is not enrolled under this grant")
    if observation.grant_id != grant.grant_id:
        raise ContractError("grant ID mismatch")
    if observation.purpose not in grant.purposes:
        raise ContractError("purpose is not consented")
    if observation.data_category not in grant.data_categories:
        raise ContractError("data category is not consented")
    if "observations:write" not in grant.scopes:
        raise ContractError("observation write scope is not consented")
