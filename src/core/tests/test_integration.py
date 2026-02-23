from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status
from unittest.mock import patch, Mock
from core.models import Post, Comment
from core.services.instagram_client import InstagramAPIError


class CommentIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.post = Post.objects.create(instagram_post_id='instagram_post_123',caption='Test post',media_type='IMAGE',
                                        media_url='https://test.com/image.jpg',permalink='https://instagram.com/p/123',
                                        username='test_user',timestamp=timezone.now())
        self.url = reverse('post-comment', args=[self.post.id])

    @patch('core.views.InstagramClient')
    def test_successful_comment_creation(self, mock_client_class):
        mock_client = Mock()
        mock_client.post_comment.return_value = {'id': 'instagram_comment_456'}
        mock_client_class.return_value = mock_client
        response = self.client.post(self.url, {'text': 'Great post!'}, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['text'] == 'Great post!'
        assert Comment.objects.count() == 1

    def test_comment_post_not_found_in_local_db(self):
        url = reverse('post-comment', args=[999])
        response = self.client.post(url, {'text': 'Test'}, format='json')
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert Comment.objects.count() == 0

    @patch('core.views.InstagramClient')
    def test_comment_post_not_on_instagram(self, mock_client_class):
        mock_client = Mock()
        mock_client.post_comment.side_effect = InstagramAPIError(message="Media not found", status_code=404)
        mock_client_class.return_value = mock_client
        response = self.client.post(self.url, {'text': 'Test'}, format='json')
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert Comment.objects.count() == 0