from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from blogs.models import Blog, Category, StoredMedia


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


class DatabaseStorageTests(TestCase):
    def test_uploaded_post_image_is_stored_and_served_from_db(self):
        self.client.post(
            reverse("register"),
            {
                "username": "imgauthor",
                "email": "imgauthor@example.com",
                "password1": "imgauthor123",
                "password2": "imgauthor123",
                "terms": "on",
            },
        )
        self.client.post(
            reverse("login"),
            {"username": "imgauthor", "password": "imgauthor123"},
        )
        category = Category.objects.create(category_name="Tech")
        png_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0"
            b"\x00\x00\x03\x01\x01\x00\xc9\xfe\x92\xef\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        img = SimpleUploadedFile("db_cover.png", png_bytes, content_type="image/png")

        response = self.client.post(
            reverse("add_post"),
            {
                "title": "DB Image Post",
                "category": category.id,
                "featured_img": img,
                "short_description": "Testing DB image storage.",
                "blog_body": "Image should be served from StoredMedia.",
                "status": "Published",
            },
        )
        self.assertRedirects(response, reverse("posts"))

        post = Blog.objects.get(title="DB Image Post")
        self.assertTrue(StoredMedia.objects.filter(name=post.featured_img.name).exists())

        media_response = self.client.get(post.featured_img.url)
        self.assertEqual(media_response.status_code, 200)
        self.assertEqual(media_response["Content-Type"], "image/png")
        self.assertEqual(media_response.content, png_bytes)
