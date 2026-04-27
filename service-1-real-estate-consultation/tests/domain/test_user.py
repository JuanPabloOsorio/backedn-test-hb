import unittest

from app.domain.user import User


class UserTests(unittest.TestCase):
    def test_authenticate_returns_true_for_matching_password(self) -> None:
        user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            password="safe-password",
        )

        self.assertTrue(user.authenticate("safe-password"))

    def test_authenticate_returns_false_for_invalid_password(self) -> None:
        user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            password="safe-password",
        )

        self.assertFalse(user.authenticate("wrong-password"))

    def test_like_property_adds_property_only_once(self) -> None:
        user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            password="safe-password",
        )

        user.like_property(10)
        user.like_property(10)

        self.assertEqual([like.property_id for like in user.likes], [10])

    def test_unlike_property_removes_property(self) -> None:
        user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            password="safe-password",
        )
        user.like_property(9)

        user.unlike_property(9)

        self.assertFalse(user.has_liked(9))

    def test_like_property_rejects_non_positive_id(self) -> None:
        user = User(
            id=1,
            username="alice",
            email="alice@example.com",
            password="safe-password",
        )

        with self.assertRaises(ValueError):
            user.like_property(0)


if __name__ == "__main__":
    unittest.main()
