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
