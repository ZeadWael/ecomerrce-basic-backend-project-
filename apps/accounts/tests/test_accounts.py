from apps.base_test import StoreTestCase, User


class AccountTests(StoreTestCase):
    def register(self, **changes):
        data = {"username": "new", "email": "new@example.com", "password": "Str0ng-pass-99"}
        data.update(changes)
        self.client.force_authenticate(None)
        return self.client.post("/api/auth/register/", data)

    def test_register_then_login_and_read_profile(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)

        token = self.client.post(
            "/api/auth/login/", {"username": "new", "password": "Str0ng-pass-99"}
        ).data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(self.client.get("/api/auth/profile/").data["username"], "new")

    def test_weak_password_and_duplicate_email_are_rejected(self):
        self.assertEqual(self.register(password="123").status_code, 400)
        self.assertEqual(self.register(email="buyer@example.com").status_code, 400)

    def test_register_cannot_create_staff(self):
        self.register(is_staff=True)
        self.assertFalse(User.objects.get(username="new").is_staff)

    def test_addresses_are_private(self):
        theirs = self.make_address(self.other)
        self.assertEqual(self.client.get(f"/api/auth/addresses/{theirs.pk}/").status_code, 404)
        self.assertEqual(self.client.get("/api/auth/addresses/").data["count"], 1)
