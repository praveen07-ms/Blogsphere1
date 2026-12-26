from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from blogs.models import Post

from .models import Comment

User = get_user_model()


class CommentAPITests(APITestCase):
    def setUp(self):
        self.author = User.objects.create_user("author", "a@example.com", "pw12345678!")
        self.reader = User.objects.create_user("reader", "r@example.com", "pw12345678!")
        self.other = User.objects.create_user("other", "o@example.com", "pw12345678!")
        self.post = Post.objects.create(author=self.author, title="Commentable Post", content="x" * 50, status="published")
        self.url = f"/api/posts/{self.post.id}/comments/"

    def test_list_is_public(self):
        Comment.objects.create(post=self.post, author=self.reader, content="Nice!")
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data[0]["content"], "Nice!")

    def test_anonymous_cannot_comment(self):
        self.assertEqual(self.client.post(self.url, {"content": "hi"}, format="json").status_code, 401)

    def test_add_comment_and_empty_rejected(self):
        self.client.force_authenticate(self.reader)
        r = self.client.post(self.url, {"content": "Great read"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["author"], "reader")
        self.assertEqual(self.client.post(self.url, {"content": "   "}, format="json").status_code, 400)
        self.assertEqual(self.client.post(self.url, {}, format="json").status_code, 400)
        self.assertEqual(Comment.objects.count(), 1)

    def test_edit_and_delete_own_comment(self):
        c = Comment.objects.create(post=self.post, author=self.reader, content="Original")
        self.client.force_authenticate(self.reader)
        r = self.client.put(f"/api/comments/{c.id}/", {"content": "Edited"}, format="json")
        self.assertEqual(r.status_code, 200)
        c.refresh_from_db()
        self.assertEqual(c.content, "Edited")
        self.assertEqual(self.client.delete(f"/api/comments/{c.id}/").status_code, 204)
        self.assertFalse(Comment.objects.exists())

    def test_cannot_modify_others_comment(self):
        c = Comment.objects.create(post=self.post, author=self.reader, content="Mine")
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.put(f"/api/comments/{c.id}/", {"content": "Hack"}, format="json").status_code, 403)
        self.assertEqual(self.client.delete(f"/api/comments/{c.id}/").status_code, 403)
        c.refresh_from_db()
        self.assertEqual(c.content, "Mine")

    def test_replies_are_nested_and_limited_to_one_level(self):
        parent = Comment.objects.create(post=self.post, author=self.reader, content="Parent")
        self.client.force_authenticate(self.other)
        r = self.client.post(self.url, {"content": "Reply", "parent": parent.id}, format="json")
        self.assertEqual(r.status_code, 201)
        nested = self.client.post(self.url, {"content": "Too deep", "parent": r.data["id"]}, format="json")
        self.assertEqual(nested.status_code, 400)
        listing = self.client.get(self.url).data
        self.assertEqual(len(listing), 1)
        self.assertEqual(listing[0]["replies"][0]["content"], "Reply")

    def test_draft_post_comments_are_private_and_missing_post_404(self):
        draft = Post.objects.create(author=self.author, title="Draft Post Here", content="x" * 50)
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.get(f"/api/posts/{draft.id}/comments/").status_code, 404)
        self.assertEqual(self.client.get("/api/posts/99999/comments/").status_code, 404)


class CommentPageTests(TestCase):
    def test_detail_page_has_comment_section(self):
        user = User.objects.create_user("u", "u@example.com", "pw12345678!")
        post = Post.objects.create(author=user, title="Page With Comments", content="x" * 50, status="published")
        r = self.client.get(post.get_absolute_url())
        self.assertContains(r, 'id="comments-app"')
        self.assertContains(r, "Log in")
        self.client.force_login(user)
        self.assertContains(self.client.get(post.get_absolute_url()), 'id="comment-form"')
