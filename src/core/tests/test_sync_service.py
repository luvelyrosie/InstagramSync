from django.test import TestCase
from unittest.mock import patch, Mock
from core.models import Post
from core.services.sync_service import SyncService
from core.services.instagram_client import InstagramAPIError


class TestSyncService(TestCase):
    def setUp(self):
        self.service = SyncService()
        self.mock_media = [
            {
                'id': '123456',
                'caption': 'First test post',
                'media_type': 'IMAGE',
                'media_url': 'https://test.com/1.jpg',
                'permalink': 'https://instagram.com/p/123456',
                'timestamp': '2024-01-01T12:00:00+0000',
                'username': 'test_user'
            },
            {
                'id': '789012',
                'caption': 'Second test post',
                'media_type': 'VIDEO',
                'media_url': 'https://test.com/2.mp4',
                'permalink': 'https://instagram.com/p/789012',
                'timestamp': '2024-01-02T12:00:00+0000',
                'username': 'test_user'
            }
        ]

    @patch('core.services.sync_service.InstagramClient')
    def test_sync_all_creates_posts(self, mock_client_class):
        mock_client = Mock()
        mock_client.get_all_user_media.return_value = self.mock_media
        mock_client_class.return_value = mock_client
        service = SyncService(client=mock_client)
        stats = service.sync_all()
        assert stats['total_fetched'] == 2
        assert stats['created'] == 2
        assert stats['updated'] == 0
        assert Post.objects.count() == 2

    @patch('core.services.sync_service.InstagramClient')
    def test_sync_all_updates_existing_posts(self, mock_client_class):
        Post.objects.create(instagram_post_id='123456',caption='Old caption',media_type='IMAGE',
                            media_url='https://old.com/1.jpg',permalink='https://instagram.com/p/123456',
                            username='test_user',timestamp='2024-01-01T12:00:00+0000')

        mock_client = Mock()
        mock_client.get_all_user_media.return_value = [{
            'id': '123456',
            'caption': 'Updated caption',
            'media_type': 'IMAGE',
            'media_url': 'https://test.com/1.jpg',
            'permalink': 'https://instagram.com/p/123456',
            'timestamp': '2024-01-01T12:00:00+0000',
            'username': 'test_user'
        }]
        mock_client_class.return_value = mock_client
        service = SyncService(client=mock_client)
        stats = service.sync_all()
        assert stats['updated'] == 1
        post = Post.objects.get(instagram_post_id='123456')
        assert post.caption == 'Updated caption'

    @patch('core.services.sync_service.InstagramClient')
    def test_sync_handles_api_error(self, mock_client_class):
        mock_client = Mock()
        mock_client.get_all_user_media.side_effect = InstagramAPIError(
            message="API error", status_code=400)
        mock_client_class.return_value = mock_client
        service = SyncService(client=mock_client)
        stats = service.sync_all()
        assert stats['total_fetched'] == 0
        assert len(stats['errors']) == 1
        assert 'API error' in stats['errors'][0]['error']

    def test_upsert_post_creates_new(self):
        media_data = {
            'id': 'new123',
            'caption': 'Brand new post',
            'media_type': 'IMAGE',
            'media_url': 'https://test.com/new.jpg',
            'permalink': 'https://instagram.com/p/new123',
            'timestamp': '2024-01-03T12:00:00+0000',
            'username': 'test_user'
        }

        post, created = self.service._upsert_post(media_data)
        assert created is True
        assert post.instagram_post_id == 'new123'