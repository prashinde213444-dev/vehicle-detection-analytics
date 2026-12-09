import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from pydantic import ValidationError

from app.db import database
from app.main import summary
from app.schemas import VehicleEventCreate


class FakePool:
    def __init__(self) -> None:
        self.fetch_calls = 0

    async def fetchval(self, query: str) -> int:
        return 2

    async def fetch(self, query: str) -> list[dict]:
        self.fetch_calls += 1
        if self.fetch_calls == 1:
            return [{"label": "car", "count": 2}]
        if self.fetch_calls == 2:
            return [{"label": "unknown", "count": 2}]
        return [{"label": "in", "count": 1}, {"label": "out", "count": 1}]


class ApiTests(unittest.IsolatedAsyncioTestCase):
    def test_event_requires_timezone_aware_timestamp(self) -> None:
        payload = {
            "source_id": "camera-1",
            "pipeline_session_id": "session-1",
            "track_id": 1,
            "line_id": "main",
            "vehicle_type": "car",
            "direction": "in",
            "confidence": 0.9,
            "crossed_at": datetime(2026, 1, 1),
        }
        with self.assertRaises(ValidationError):
            VehicleEventCreate(**payload)

    def test_event_accepts_valid_attributes(self) -> None:
        payload = VehicleEventCreate(
            source_id="camera-1",
            pipeline_session_id="session-1",
            track_id=1,
            line_id="main",
            vehicle_type="car",
            direction="in",
            confidence=0.9,
            crossed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )
        self.assertEqual(payload.direction, "in")
        self.assertEqual(payload.vehicle_color, "unknown")

    async def test_summary_shapes_database_aggregations(self) -> None:
        fake_pool = FakePool()
        with patch.object(database, "_pool", fake_pool):
            result = await summary()
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["by_type"], [{"label": "car", "count": 2}])
        self.assertEqual(result["by_color"], [{"label": "unknown", "count": 2}])
        self.assertEqual(result["by_direction"], [
            {"label": "in", "count": 1},
            {"label": "out", "count": 1},
        ])


if __name__ == "__main__":
    unittest.main()
