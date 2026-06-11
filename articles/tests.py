from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from .models import Article, Comment


class NewspaperTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="testuser", email="test@email.com", password="password123"
        )
        cls.other_user = get_user_model().objects.create_user(
            username="otheruser", email="other@email.com", password="password456"
        )
        cls.article = Article.objects.create(
            title="Test Title",
            body="Test body content.",
            author=cls.user,
        )
        cls.comment = Comment.objects.create(
            article=cls.article,
            comment="Great article!",
            author=cls.user,
        )

    def test_article_content(self):
        self.assertEqual(self.article.title, "Test Title")
        self.assertEqual(self.article.body, "Test body content.")
        self.assertEqual(self.article.author.username, "testuser")
        self.assertEqual(str(self.article), "Test Title")
        self.assertEqual(self.article.get_absolute_url(), f"/article/{self.article.pk}/")

    def test_comment_content(self):
        self.assertEqual(self.comment.comment, "Great article!")
        self.assertEqual(self.comment.author.username, "testuser")
        self.assertEqual(str(self.comment), "Great article!")
        self.assertEqual(self.comment.article, self.article)

    def test_home_page_view(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "home.html")
        self.assertContains(response, "Test Title")

    def test_article_detail_page_view(self):
        response = self.client.get(reverse("article_detail", kwargs={"pk": self.article.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "article_detail.html")
        self.assertContains(response, "Test Title")
        self.assertContains(response, "Great article!")

    def test_article_create_view_requires_login(self):
        response = self.client.get(reverse("article_new"))
        self.assertEqual(response.status_code, 302)  # Redirects to login

    def test_article_create_view_logged_in(self):
        self.client.login(username="testuser", password="password123")
        response = self.client.get(reverse("article_new"))
        self.assertEqual(response.status_code, 200)
        
        # Test post request
        post_response = self.client.post(reverse("article_new"), {
            "title": "New Title",
            "body": "New body content."
        })
        self.assertEqual(post_response.status_code, 302) # redirects to detail
        new_article = Article.objects.get(title="New Title")
        self.assertEqual(new_article.author, self.user)

    def test_article_update_view_requires_author(self):
        self.client.login(username="otheruser", password="password456")
        response = self.client.get(reverse("article_edit", kwargs={"pk": self.article.pk}))
        self.assertEqual(response.status_code, 403) # Forbidden

    def test_article_update_view_by_author(self):
        self.client.login(username="testuser", password="password123")
        response = self.client.get(reverse("article_edit", kwargs={"pk": self.article.pk}))
        self.assertEqual(response.status_code, 200)
        
        post_response = self.client.post(reverse("article_edit", kwargs={"pk": self.article.pk}), {
            "title": "Updated Title",
            "body": "Updated body content."
        })
        self.assertEqual(post_response.status_code, 302)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, "Updated Title")

    def test_article_delete_view_requires_author(self):
        self.client.login(username="otheruser", password="password456")
        response = self.client.post(reverse("article_delete", kwargs={"pk": self.article.pk}))
        self.assertEqual(response.status_code, 403) # Forbidden

    def test_article_delete_view_by_author(self):
        self.client.login(username="testuser", password="password123")
        response = self.client.post(reverse("article_delete", kwargs={"pk": self.article.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Article.objects.filter(pk=self.article.pk).exists())

    def test_article_create_with_image(self):
        self.client.login(username="testuser", password="password123")
        small_gif = (
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x00\x00\x00\x21\xf9\x04'
            b'\x01\x0a\x00\x01\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02'
            b'\x02\x4c\x01\x00\x3b'
        )
        uploaded_image = SimpleUploadedFile("small.gif", small_gif, content_type="image/gif")
        
        response = self.client.post(reverse("article_new"), {
            "title": "Image Article",
            "body": "This article has an image.",
            "image": uploaded_image
        })
        self.assertEqual(response.status_code, 302)
        
        article = Article.objects.get(title="Image Article")
        self.assertTrue(article.image)
        self.assertTrue(article.image.name.endswith("small.gif"))
        
        # Clean up the test image
        article.image.delete()
