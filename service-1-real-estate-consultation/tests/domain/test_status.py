import unittest

from app.domain.status import Status, StatusHistory


class StatusTests(unittest.TestCase):
    def test_status_creation_with_valid_data(self) -> None:
        status = Status(id=1, name="pre_venta", label="Preventa")

        self.assertEqual(status.name, "pre_venta")
        self.assertEqual(status.label, "Preventa")

    def test_status_rejects_empty_name(self) -> None:
        with self.assertRaises(ValueError):
            Status(id=1, name="   ", label="Preventa")

    def test_status_rejects_non_positive_id(self) -> None:
        with self.assertRaises(ValueError):
            Status(id=0, name="pre_venta", label="Preventa")


class StatusHistoryTests(unittest.TestCase):
    def test_status_history_creation_with_valid_data(self) -> None:
        history = StatusHistory(
            id=10,
            property_id=21,
            status_id=3,
            update_date="2026-01-10 15:30:00",
        )

        self.assertEqual(history.property_id, 21)
        self.assertEqual(history.status_id, 3)

    def test_status_history_rejects_invalid_identifiers(self) -> None:
        with self.assertRaises(ValueError):
            StatusHistory(
                id=10,
                property_id=0,
                status_id=3,
                update_date="2026-01-10 15:30:00",
            )

    def test_status_history_rejects_empty_update_date(self) -> None:
        with self.assertRaises(ValueError):
            StatusHistory(id=10, property_id=21, status_id=3, update_date="   ")


if __name__ == "__main__":
    unittest.main()

