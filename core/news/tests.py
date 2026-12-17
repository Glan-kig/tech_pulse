from django.contrib.auth.models import User
from django.core import mail
from django.test import override_settings
from django.urls import reverse
from unittest.mock import patch
from rest_framework.test import APITestCase

from .models import Article, Comment
from .tasks import send_comment_reply_email_task


@override_settings(
	EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
	DEFAULT_FROM_EMAIL='TechPulse <no-reply@example.com>',
)
class CommentReplyApiTests(APITestCase):
	def setUp(self):
		self.comment_author = User.objects.create_user(
			username='comment-author',
			email='author@example.com',
			password='test-password',
		)
		self.reply_author = User.objects.create_user(
			username='reply-author',
			email='reply@example.com',
			password='test-password',
		)
		self.article = Article.objects.create(
			title='Tech article',
			summary='Article summary',
		)
		self.parent = Comment.objects.create(
			article=self.article,
			author=self.comment_author,
			content='Commentaire initial',
		)
		self.client.force_authenticate(user=self.reply_author)

	def test_api_creates_reply_and_schedules_email_after_commit(self):
		with patch('news.api_views.run_email_in_background') as dispatch:
			with self.captureOnCommitCallbacks(execute=True):
				response = self.client.post(
					reverse('comment-list'),
					{
						'article': self.article.pk,
						'parent': self.parent.pk,
						'content': 'Ma réponse',
					},
					format='json',
				)

		self.assertEqual(response.status_code, 201)
		self.assertEqual(response.data['parent'], self.parent.pk)
		dispatch.assert_called_once_with(
			send_comment_reply_email_task,
			response.data['id'],
		)

	def test_api_rejects_parent_from_another_article(self):
		other_article = Article.objects.create(
			title='Autre article',
			summary='Autre résumé',
		)

		response = self.client.post(
			reverse('comment-list'),
			{
				'article': other_article.pk,
				'parent': self.parent.pk,
				'content': 'Réponse invalide',
			},
			format='json',
		)

		self.assertEqual(response.status_code, 400)
		self.assertIn('parent', response.data)

	def test_api_allows_reply_to_another_reply(self):
		existing_reply = Comment.objects.create(
			article=self.article,
			author=self.comment_author,
			parent=self.parent,
			content='Réponse existante',
		)

		response = self.client.post(
			reverse('comment-list'),
			{
				'article': self.article.pk,
				'parent': existing_reply.pk,
				'content': 'Réponse à la réponse',
			},
			format='json',
		)

		self.assertEqual(response.status_code, 201)
		self.assertEqual(response.data['parent'], existing_reply.pk)

	def test_api_rejects_parent_that_would_create_a_cycle(self):
		reply = Comment.objects.create(
			article=self.article,
			author=self.reply_author,
			parent=self.parent,
			content='Réponse',
		)

		response = self.client.patch(
			reverse('comment-detail', args=[self.parent.pk]),
			{'parent': reply.pk},
			format='json',
		)

		self.assertEqual(response.status_code, 400)
		self.assertIn('parent', response.data)

	def test_reply_email_is_sent_to_parent_author(self):
		reply = Comment.objects.create(
			article=self.article,
			author=self.reply_author,
			parent=self.parent,
			content='Réponse à notifier',
		)

		send_comment_reply_email_task(reply.pk)

		self.assertEqual(len(mail.outbox), 1)
		self.assertEqual(mail.outbox[0].to, [self.comment_author.email])
		self.assertIn('Réponse à notifier', mail.outbox[0].body)
