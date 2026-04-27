import unittest
from decimal import Decimal

from app.domain.property import Property, PropertyFilters, PropertyStatus


class PropertyTests(unittest.TestCase):
    def test_property_creation_with_valid_data(self) -> None:
        property_item = Property(
            id=1,
            address="123 Main St",
            city="Bogota",
            status=PropertyStatus.EN_VENTA,
            sale_price=Decimal("250000000"),
            description="Cozy apartment",
            year_built=2015,
            condition="nuevo",
        )

        self.assertEqual(property_item.city, "Bogota")
        self.assertEqual(property_item.status, PropertyStatus.EN_VENTA)

    def test_property_rejects_non_positive_price(self) -> None:
        with self.assertRaises(ValueError):
            Property(
                id=1,
                address="123 Main St",
                city="Bogota",
                status=PropertyStatus.EN_VENTA,
                sale_price=Decimal("0"),
                description="Cozy apartment",
                year_built=2015,
                condition="nuevo",
            )

    def test_property_filters_match_expected_fields(self) -> None:
        property_item = Property(
            id=2,
            address="456 Oak Ave",
            city="Medellin",
            status=PropertyStatus.PRE_VENTA,
            sale_price=Decimal("340000000"),
            description="House with patio",
            year_built=2018,
            condition="usado",
        )
        filters = PropertyFilters(year_built=2018, city="medellin", condition="USADO")

        self.assertTrue(property_item.matches_filters(filters))

    def test_property_filters_return_false_on_mismatch(self) -> None:
        property_item = Property(
            id=3,
            address="789 Pine Rd",
            city="Cali",
            status=PropertyStatus.VENDIDO,
            sale_price=Decimal("410000000"),
            description="Family home",
            year_built=2010,
            condition="refaccionado",
        )
        filters = PropertyFilters(city="Bogota")

        self.assertFalse(property_item.matches_filters(filters))

    def test_visible_payload_contains_required_fields(self) -> None:
        property_item = Property(
            id=4,
            address="12 Sunset Blvd",
            city="Barranquilla",
            status=PropertyStatus.EN_VENTA,
            sale_price=Decimal("190000000"),
            description="Near downtown",
            year_built=2012,
            condition="nuevo",
        )

        payload = property_item.to_visible_payload()

        self.assertEqual(
            set(payload.keys()),
            {"address", "city", "status", "sale_price", "description"},
        )


if __name__ == "__main__":
    unittest.main()

