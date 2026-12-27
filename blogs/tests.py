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
