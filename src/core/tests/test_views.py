from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status
from unittest.mock import patch, Mock
from core.models import Post, Comment
from core.services.instagram_client import InstagramAPIError


class TestSyncView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('sync')

    @patch('core.views.SyncService')
    def test_sync_success(self, mock_service_class):
        mock_service = Mock()
        mock_service.sync_all.return_value = {
            'total_fetched': 5, 'created': 3, 'updated': 2,
            'failed': 0, 'errors': []
        }
        mock_service_class.return_value = mock_service
        response = self.client.post(self.url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['total_fetched'] == 5

    @patch('core.views.SyncService')
    def test_sync_with_errors(self, mock_service_class):
        mock_service = Mock()
        mock_service.sync_all.return_value = {
            'total_fetched': 5, 'created': 2, 'updated': 2,
            'failed': 1, 'errors': [{'media_id': '123', 'error': 'Failed'}]
        }
        mock_service_class.return_value = mock_service
        response = self.client.post(self.url)
        assert response.status_code == status.HTTP_207_MULTI_STATUS
        assert response.data['failed'] == 1


class TestPostListView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('post-list')
        for i in range(15):
            Post.objects.create(instagram_post_id=f'post_{i}',caption=f'Caption {i}',media_type='IMAGE',
                                media_url=f'https://test.com/{i}.jpg',permalink=f'https://instagram.com/p/{i}',
                                username='test_user',timestamp=timezone.now())

    def test_list_posts(self):
        response = self.client.get(self.url)
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
        assert len(response.data['results']) == 10

    def test_pagination(self):
        response = self.client.get(f'{self.url}?page_size=5')
        assert len(response.data['results']) == 5


class TestPostDetailView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.post = Post.objects.create(instagram_post_id='post_123',caption='Test post',media_type='IMAGE',
                                        media_url='https://test.com/image.jpg',permalink='https://instagram.com/p/123',
                                        username='test_user',timestamp=timezone.now())
        
        self.url = reverse('post-detail', args=[self.post.id])

    def test_get_post(self):
        response = self.client.get(self.url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['instagram_post_id'] == 'post_123'

    def test_get_nonexistent_post(self):
        url = reverse('post-detail', args=[999])
        response = self.client.get(url)
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestCommentView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.post = Post.objects.create(instagram_post_id='post_123',caption='Test post',media_type='IMAGE',
                                        media_url='https://test.com/image.jpg',permalink='https://instagram.com/p/123',
                                        username='test_user',timestamp=timezone.now())
        
        self.url = reverse('post-comment', args=[self.post.id])

    @patch('core.views.InstagramClient')
    def test_create_comment_success(self, mock_client_class):
        mock_client = Mock()
        mock_client.post_comment.return_value = {'id': 'comment_456'}
        mock_client_class.return_value = mock_client
        response = self.client.post(self.url, {'text': 'Great post!'}, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['text'] == 'Great post!'
        assert Comment.objects.count() == 1

    def test_create_comment_empty_text(self):
        response = self.client.post(self.url, {'text': ''}, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @patch('core.views.InstagramClient')
    def test_create_comment_instagram_error(self, mock_client_class):
        mock_client = Mock()
        mock_client.post_comment.side_effect = InstagramAPIError(
            message="Media not found", status_code=404)
        mock_client_class.return_value = mock_client
        response = self.client.post(self.url, {'text': 'Great post!'}, format='json')
        assert response.status_code == status.HTTP_404_NOT_FOUND