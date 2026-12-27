from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse


class RegistrationTests(TestCase):
    def test_registration_creates_editor_group_and_assigns_user(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "neweditor",
                "email": "neweditor@example.com",
                "password1": "strong-register-pass-2026",
                "password2": "strong-register-pass-2026",
                "terms": "on",
            },
        )

        self.assertRedirects(response, reverse("login"))
        user = User.objects.get(username="neweditor")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.groups.filter(name="Editor").exists())
        self.assertTrue(Group.objects.filter(name="Editor").exists())
        self.assertTrue(user.has_perm("blogs.add_blog"))
        self.assertTrue(user.has_perm("blogs.change_blog"))
        self.assertTrue(user.has_perm("blogs.delete_blog"))

    def test_registration_allows_password_same_as_username_and_alphanumeric(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "ranjit123",
                "email": "ranjit123@example.com",
                "password1": "ranjit123",
                "password2": "ranjit123",
                "terms": "on",
            },
        )
        self.assertRedirects(response, reverse("login"))
        self.assertTrue(User.objects.filter(username="ranjit123").exists())


class LoginTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="RanjitBlog",
            email="ranjit@example.com",
            password="ranjit123",
        )

    def test_login_with_username_case_insensitive(self):
        response = self.client.post(
            reverse("login"),
            {"username": "ranjitblog", "password": "ranjit123"},
        )
        self.assertRedirects(response, reverse("home"))

    def test_login_with_email(self):
        response = self.client.post(
            reverse("login"),
            {"username": "RANJIT@EXAMPLE.COM", "password": "ranjit123"},
        )
        self.assertRedirects(response, reverse("home"))

    def test_login_invalid_password_fails(self):
        response = self.client.post(
            reverse("login"),
            {"username": "ranjit@example.com", "password": "wrongpass"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please enter a correct")
