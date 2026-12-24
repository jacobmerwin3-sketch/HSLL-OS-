import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from hsll_os.contracts import (
    CloudObservation, ConsentGrant, ContractError, DeviceConsentGrant,
    DeviceObservation, authorize_device_observation, authorize_observation,
)


class CloudContractTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 23, 12, tzinfo=timezone.utc)
        self.grant = ConsentGrant(
            grant_id="grant-001", tenant_id="tenant-a", owner_subject="owner-a",
            provider="google-cloud", scopes=frozenset({"observations:write"}),
            purposes=frozenset({"soulprint-sync"}),
            data_categories=frozenset({"bio_envio"}),
            expires_at=self.now + timedelta(hours=1),
        )
        self.observation = CloudObservation(
            event_id="event-000000000001", tenant_id="tenant-a",
            provider="google-cloud", source="authorized-provider-export",
            source_kind="provider_cloud_api", metric="heart_rate", unit="bpm",
            value=72, observed_at=self.now - timedelta(minutes=1),
            retrieved_at=self.now, evidence_class="reported", freshness="recent",
            grant_id="grant-001", purpose="soulprint-sync", data_category="bio_envio",
        )

    def test_authorized_cloud_observation_passes(self):
        authorize_observation(self.grant, self.observation, now=self.now)

    def test_device_sources_are_not_accepted_by_cloud_contract(self):
        with self.assertRaises(ContractError):
            replace(self.observation, source_kind="pixel_companion")

    def test_revoked_or_expired_cloud_grant_is_rejected(self):
        with self.assertRaises(ContractError):
            authorize_observation(replace(self.grant, status="revoked"), self.observation, now=self.now)
        with self.assertRaises(ContractError):
            authorize_observation(replace(self.grant, expires_at=self.now), self.observation, now=self.now)

    def test_cloud_tenant_provider_purpose_category_and_scope_are_bound(self):
        for grant in (
            replace(self.grant, tenant_id="tenant-b"),
            replace(self.grant, provider="other-provider"),
            replace(self.grant, purposes=frozenset({"other-purpose"})),
            replace(self.grant, data_categories=frozenset({"other-category"})),
            replace(self.grant, scopes=frozenset()),
        ):
            with self.subTest(grant=grant), self.assertRaises(ContractError):
                authorize_observation(grant, self.observation, now=self.now)

    def test_cloud_timestamp_and_value_validation(self):
        with self.assertRaises(ContractError):
            replace(self.observation, observed_at=datetime(2026, 12, 23, 11))
        with self.assertRaises(ContractError):
            replace(self.observation, observed_at=self.now + timedelta(seconds=1))
        with self.assertRaises(ContractError):
            replace(self.observation, value=float("nan"))
        with self.assertRaises(ContractError):
            replace(self.observation, value="x" * 5000)


class PixelDeviceContractTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 23, 12, tzinfo=timezone.utc)
        self.grant = DeviceConsentGrant(
            grant_id="pixel-grant-1", tenant_id="tenant-a", owner_subject="owner-a",
            device_id="pixel-device-1",
            scopes=frozenset({"observations:write"}),
            purposes=frozenset({"energy-dashboard"}),
            data_categories=frozenset({"battery", "health_activity"}),
            expires_at=self.now + timedelta(hours=1),
        )
        self.observation = DeviceObservation(
            event_id="pixel-event-1", tenant_id="tenant-a", device_id="pixel-device-1",
            source="hsll-pixel-companion", source_kind="pixel_companion",
            metric="battery_level", unit="percent", value=84,
            observed_at=self.now - timedelta(seconds=30), received_at=self.now,
            evidence_class="measured", freshness="current",
            grant_id="pixel-grant-1", purpose="energy-dashboard",
            data_category="battery",
        )

    def test_authorized_pixel_observation_passes(self):
        authorize_device_observation(self.grant, self.observation, now=self.now)

    def test_device_tenant_identity_grant_purpose_category_and_scope_are_bound(self):
        bad_observations = (
            replace(self.observation, tenant_id="tenant-b"),
            replace(self.observation, device_id="another-pixel"),
            replace(self.observation, grant_id="other-grant"),
            replace(self.observation, purpose="other-purpose"),
            replace(self.observation, data_category="camera"),
        )
        for observation in bad_observations:
            with self.subTest(observation=observation), self.assertRaises(ContractError):
                authorize_device_observation(self.grant, observation, now=self.now)
        with self.assertRaises(ContractError):
            authorize_device_observation(replace(self.grant, scopes=frozenset()),
                                         self.observation, now=self.now)

    def test_revocation_and_expiry_are_enforced(self):
        with self.assertRaises(ContractError):
            authorize_device_observation(replace(self.grant, status="revoked"),
                                         self.observation, now=self.now)
        with self.assertRaises(ContractError):
            authorize_device_observation(replace(self.grant, expires_at=self.now),
                                         self.observation, now=self.now)

    def test_replay_is_rejected_when_seen_id_is_supplied(self):
        with self.assertRaises(ContractError):
            authorize_device_observation(self.grant, self.observation, now=self.now,
                                         seen_event_ids=frozenset({"pixel-event-1"}))

    def test_unsupported_sources_categories_and_clock_skew_are_rejected(self):
        with self.assertRaises(ContractError):
            replace(self.observation, source_kind="camera_background")
        with self.assertRaises(ContractError):
            replace(self.observation, data_category="microphone")
        with self.assertRaises(ContractError):
            replace(self.observation, observed_at=self.now + timedelta(minutes=3))

    def test_no_empty_or_unavailable_sample_is_fabricated(self):
        with self.assertRaises(ContractError):
            replace(self.observation, value=None)
        # Unknown is permitted only as an explicit evidence classification;
        # the UI must still render unavailable values as unavailable, not zero.
        unknown = replace(self.observation, evidence_class="unknown")
        authorize_device_observation(self.grant, unknown, now=self.now)


if __name__ == "__main__":
    unittest.main()
