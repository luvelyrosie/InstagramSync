from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status
from unittest.mock import patch, Mock
from core.models import Post
from core.services.instagram_client import InstagramAPIError


class TestErrorHandling(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.post = Post.objects.create(instagram_post_id='post_123',caption='Test post',media_type='IMAGE',
                                        media_url='https://test.com/image.jpg',permalink='https://instagram.com/p/123',
                                        username='test_user',timestamp=timezone.now())

    def test_nonexistent_url_returns_404(self):
        response = self.client.get('/api/nonexistent/')
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_nonexistent_post_returns_json_error(self):
        url = reverse('post-detail', args=[999])
        response = self.client.get(url)
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.headers['Content-Type'] == 'application/json'
        assert 'errors' in response.data

    def test_validation_error_returns_json(self):
        url = reverse('post-comment', args=[self.post.id])
        response = self.client.post(url, {'text': ''}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.headers['Content-Type'] == 'application/json'

    @patch('core.views.InstagramClient')
    def test_instagram_404_error(self, mock_client_class):
        mock_client = Mock()
        mock_client.post_comment.side_effect = InstagramAPIError(message="Media not found", status_code=404)
        mock_client_class.return_value = mock_client
        url = reverse('post-comment', args=[self.post.id])
        response = self.client.post(url, {'text': 'Test'}, format='json')
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert 'Post not found' in response.data['errors']['message']