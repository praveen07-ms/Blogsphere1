from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

User = get_user_model()
STRONG = "Sup3r-Secret-Pass!"


class AuthWebTests(TestCase):
    def test_register_creates_user_with_hashed_password_and_profile(self):
        r = self.client.post(reverse("accounts:register"), {"username": "alice", "email": "Alice@Example.com", "password1": STRONG, "password2": STRONG})
        self.assertRedirects(r, reverse("dashboard:dashboard"))
        user = User.objects.get(username="alice")
        self.assertEqual(user.email, "alice@example.com")
        self.assertNotEqual(user.password, STRONG)
        self.assertTrue(user.check_password(STRONG))
        self.assertTrue(hasattr(user, "profile"))

    def test_duplicate_email_and_username_rejected(self):
        User.objects.create_user("bob", "bob@example.com", STRONG)
        r = self.client.post(reverse("accounts:register"), {"username": "BOB", "email": "bob@example.com", "password1": STRONG, "password2": STRONG})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "already exists")
        self.assertEqual(User.objects.count(), 1)

    def test_password_mismatch_rejected(self):
        r = self.client.post(reverse("accounts:register"), {"username": "c", "email": "c@x.com", "password1": STRONG, "password2": "other"})
        self.assertEqual(User.objects.count(), 0)
        self.assertEqual(r.status_code, 200)

    def test_login_logout_and_wrong_password(self):
        User.objects.create_user("dave", "dave@example.com", STRONG)
        bad = self.client.post(reverse("accounts:login"), {"username": "dave", "password": "wrong"})
        self.assertEqual(bad.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.client.post(reverse("accounts:login"), {"username": "dave@example.com", "password": STRONG})  # email login
        self.assertIn("_auth_user_id", self.client.session)
        self.client.post(reverse("accounts:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_dashboard_requires_login(self):
        r = self.client.get(reverse("dashboard:dashboard"))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse("accounts:login"), r["Location"])

    def test_profile_edit_updates_data_and_hides_email_by_default(self):
        user = User.objects.create_user("eve", "eve@example.com", STRONG)
        self.client.force_login(user)
        r = self.client.post(reverse("accounts:profile_edit"), {"first_name": "Eve", "last_name": "L", "email": "eve2@example.com", "bio": "Hello"})
        self.assertRedirects(r, reverse("accounts:profile_edit"))
        user.refresh_from_db()
        self.assertEqual(user.email, "eve2@example.com")
        self.assertEqual(user.profile.bio, "Hello")
        self.client.logout()
        self.assertNotContains(self.client.get(reverse("accounts:profile", args=["eve"])), "eve2@example.com")
        user.profile.show_email = True
        user.profile.save()
        self.assertContains(self.client.get(reverse("accounts:profile", args=["eve"])), "eve2@example.com")


class AuthAPITests(APITestCase):
    def test_register_login_profile_logout_flow(self):
        r = self.client.post("/api/register/", {"username": "fay", "email": "fay@example.com", "password": STRONG, "password2": STRONG})
        self.assertEqual(r.status_code, 201)
        self.assertIn("token", r.data)
        r = self.client.post("/api/login/", {"username": "fay", "password": STRONG})
        self.assertEqual(r.status_code, 200)
        token = r.data["token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.get("/api/profile/").data["username"], "fay")
        r = self.client.put("/api/profile/", {"email": "fay@new.com", "first_name": "Fay", "bio": "Writer"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["email"], "fay@new.com")
        self.assertEqual(self.client.post("/api/logout/").status_code, 200)
        self.assertEqual(self.client.get("/api/profile/").status_code, 401)

    def test_login_with_bad_credentials(self):
        User.objects.create_user("gus", "gus@example.com", STRONG)
        r = self.client.post("/api/login/", {"username": "gus", "password": "nope"})
        self.assertEqual(r.status_code, 400)

    def test_register_validation(self):
        User.objects.create_user("hal", "hal@example.com", STRONG)
        r = self.client.post("/api/register/", {"username": "hal2", "email": "hal@example.com", "password": STRONG, "password2": STRONG})
        self.assertEqual(r.status_code, 400)
        self.assertIn("email", r.data)
        r = self.client.post("/api/register/", {"username": "ivy", "email": "ivy@x.com", "password": STRONG, "password2": "different"})
        self.assertEqual(r.status_code, 400)

    def test_profile_requires_authentication(self):
        self.assertEqual(self.client.get("/api/profile/").status_code, 401)
