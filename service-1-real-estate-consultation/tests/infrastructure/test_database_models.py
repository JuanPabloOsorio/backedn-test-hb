import unittest
from datetime import datetime

from app.infrastructure.database.models import (
    AuthUserDB,
    PropertyDB,
    StatusDB,
    StatusHistoryDB,
)


class DatabaseModelsTests(unittest.TestCase):
    def test_auth_user_model(self) -> None:
        model = AuthUserDB(
            id=1,
            password="hashed-password",
            username="alice",
            email="alice@example.com",
        )

        self.assertEqual(model.username, "alice")
        self.assertEqual(model.email, "alice@example.com")

    def test_property_model(self) -> None:
        model = PropertyDB(
            id=10,
            address="123 Main St",
            city="Bogota",
            price=250000000,
            description="Cozy apartment",
            year=2019,
        )

        self.assertEqual(model.price, 250000000)
        self.assertEqual(model.year, 2019)

    def test_status_model(self) -> None:
        model = StatusDB(id=2, name="en_venta", label="En venta")

        self.assertEqual(model.name, "en_venta")
        self.assertEqual(model.label, "En venta")

    def test_status_history_model_parses_datetime(self) -> None:
        from datetime import datetime
        
        update_dt = datetime.fromisoformat("2026-01-01T15:30:00")
        model = StatusHistoryDB(
            id=5,
            property_id=10,
            status_id=2,
            update_date=update_dt,
        )

        self.assertIsInstance(model.update_date, datetime)


if __name__ == "__main__":
    unittest.main()

