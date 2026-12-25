import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from hsll_os.contracts import (
    CloudObservation, ConsentGrant, ContractError, authorize_observation,
)


class CloudOnlyContractTests(unittest.TestCase):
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

    def test_local_device_source_is_rejected(self):
        with self.assertRaises(ContractError):
            replace(self.observation, source_kind="local_device")

    def test_revoked_or_expired_grant_is_rejected(self):
        with self.assertRaises(ContractError):
            authorize_observation(replace(self.grant, status="revoked"), self.observation, now=self.now)
        with self.assertRaises(ContractError):
            authorize_observation(replace(self.grant, expires_at=self.now), self.observation, now=self.now)

    def test_tenant_provider_purpose_and_category_are_bound(self):
        for grant in (
            replace(self.grant, tenant_id="tenant-b"),
            replace(self.grant, provider="other-provider"),
            replace(self.grant, purposes=frozenset({"other-purpose"})),
            replace(self.grant, data_categories=frozenset({"other-category"})),
            replace(self.grant, scopes=frozenset()),
        ):
            with self.subTest(grant=grant):
                with self.assertRaises(ContractError):
                    authorize_observation(grant, self.observation, now=self.now)

    def test_naive_or_future_timestamps_are_rejected(self):
        with self.assertRaises(ContractError):
            replace(self.observation, observed_at=datetime(2026, 12, 23, 11))
        with self.assertRaises(ContractError):
            replace(self.observation, observed_at=self.now + timedelta(seconds=1))

    def test_nonfinite_or_oversized_values_are_rejected(self):
        with self.assertRaises(ContractError):
            replace(self.observation, value=float("nan"))
        with self.assertRaises(ContractError):
            replace(self.observation, value="x" * 5000)

    def test_device_sensor_data_is_not_fabricated_when_unavailable(self):
        with self.assertRaises(ContractError):
            replace(self.observation, source_kind="pixel_camera")
        with self.assertRaises(ContractError):
            replace(self.observation, source_kind="health_connect_local")


if __name__ == "__main__":
    unittest.main()



class PixelCompanionContractTests(unittest.TestCase):
    def setUp(self):
        from hsll_os.contracts import (
            DeviceConsentGrant, PixelCompanionObservation, PIXEL_COMPANION_SOURCE_KIND,
        )
        self.now = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
        self.grant = DeviceConsentGrant(
            grant_id="device-grant-001", tenant_id="tenant-a", owner_subject="owner-a",
            device_id="pixel-enrolled-001",
            scopes=frozenset({"observations:write"}),
            purposes=frozenset({"bio-envio-local"}),
            data_categories=frozenset({"activity_summary"}),
            expires_at=self.now + timedelta(hours=1),
        )
        self.observation = PixelCompanionObservation(
            event_id="pixel-event-00000001", tenant_id="tenant-a", owner_subject="owner-a",
            device_id="pixel-enrolled-001", source="owner-authorized-pixel-adapter",
            source_kind=PIXEL_COMPANION_SOURCE_KIND, metric="step_count", unit="count",
            value=125, observed_at=self.now - timedelta(minutes=1), received_at=self.now,
            evidence_class="measured", freshness="current", grant_id="device-grant-001",
            purpose="bio-envio-local", data_category="activity_summary",
            processing_location="device_local", nonce="nonce-pixel-event-0001",
        )

    def test_valid_enrolled_device_observation_passes(self):
        from hsll_os.contracts import authorize_pixel_observation
        authorize_pixel_observation(self.grant, self.observation, now=self.now)

    def test_unknown_device_and_wrong_owner_are_rejected(self):
        from hsll_os.contracts import authorize_pixel_observation
        for observation in (
            replace(self.observation, device_id="unknown-device"),
            replace(self.observation, owner_subject="other-owner"),
        ):
            with self.subTest(observation=observation):
                with self.assertRaises(ContractError):
                    authorize_pixel_observation(self.grant, observation, now=self.now)

    def test_tenant_grant_purpose_category_and_scope_are_bound(self):
        from hsll_os.contracts import authorize_pixel_observation
        for grant in (
            replace(self.grant, tenant_id="tenant-b"),
            replace(self.grant, grant_id="other-grant"),
            replace(self.grant, purposes=frozenset({"other-purpose"})),
            replace(self.grant, data_categories=frozenset({"other-category"})),
            replace(self.grant, scopes=frozenset()),
        ):
            with self.subTest(grant=grant):
                with self.assertRaises(ContractError):
                    authorize_pixel_observation(grant, self.observation, now=self.now)

    def test_revoked_and_expired_device_grants_are_rejected(self):
        from hsll_os.contracts import authorize_pixel_observation
        for grant in (
            replace(self.grant, status="revoked"),
            replace(self.grant, expires_at=self.now),
        ):
            with self.subTest(grant=grant):
                with self.assertRaises(ContractError):
                    authorize_pixel_observation(grant, self.observation, now=self.now)

    def test_source_kind_nonce_and_processing_location_are_required(self):
        from hsll_os.contracts import PixelCompanionObservation
        for changes in (
            {"source_kind": "provider_cloud_api"},
            {"nonce": ""},
            {"processing_location": "unknown"},
        ):
            with self.subTest(changes=changes):
                with self.assertRaises(ContractError):
                    replace(self.observation, **changes)

    def test_bad_timestamps_and_nonfinite_values_are_rejected(self):
        for changes in (
            {"observed_at": datetime(2026, 12, 24, 11)},
            {"observed_at": self.now + timedelta(seconds=1)},
            {"value": float("nan")},
        ):
            with self.subTest(changes=changes):
                with self.assertRaises(ContractError):
                    replace(self.observation, **changes)
