from django.test import TestCase
from django.utils import timezone
from core.models import Post, Comment
from core.serializers import PostSerializer, CommentSerializer, CommentCreateSerializer, SyncResponseSerializer, PostDetailSerializer


class TestPostSerializer(TestCase):
    def setUp(self):
        self.post_data = {
            'instagram_post_id': '123456',
            'caption': 'Test caption',
            'media_type': 'IMAGE',
            'media_url': 'https://test.com/image.jpg',
            'permalink': 'https://instagram.com/p/123456',
            'username': 'test_user',
            'timestamp': timezone.now(),
        }
        self.post = Post.objects.create(**self.post_data)

    def test_serializer_contains_expected_fields(self):
        serializer = PostSerializer(instance=self.post)
        expected_fields = {
            'id', 'instagram_post_id', 'caption', 'media_type',
            'media_url', 'permalink', 'username', 'timestamp',
            'created_at', 'updated_at'
        }
        assert set(serializer.data.keys()) == expected_fields

    def test_deserialization_valid_data(self):
        new_data = {
            'instagram_post_id': '789012',
            'caption': 'New post',
            'media_type': 'VIDEO',
            'media_url': 'https://test.com/video.mp4',
            'permalink': 'https://instagram.com/p/789012',
            'username': 'test_user',
            'timestamp': timezone.now(),
        }
        serializer = PostSerializer(data=new_data)
        assert serializer.is_valid() is True

    def test_deserialization_missing_required_field(self):
        invalid_data = {'caption': 'Missing required fields'}
        serializer = PostSerializer(data=invalid_data)
        assert serializer.is_valid() is False
        assert 'instagram_post_id' in serializer.errors


class TestCommentSerializer(TestCase):
    def setUp(self):
        self.post = Post.objects.create(instagram_post_id='123456',caption='Test post',media_type='IMAGE',
                                        media_url='https://test.com/image.jpg',permalink='https://instagram.com/p/123456',
                                        username='test_user',timestamp=timezone.now(),)
        
        self.comment = Comment.objects.create(
            instagram_comment_id='comment123',
            post=self.post,
            text='Great post!',
            username='commenter',
            timestamp=timezone.now(),
        )

    def test_serializer_contains_expected_fields(self):
        serializer = CommentSerializer(instance=self.comment)
        expected_fields = {
            'id', 'instagram_comment_id', 'post', 'text',
            'username', 'timestamp', 'created_at'
        }
        assert set(serializer.data.keys()) == expected_fields

    def test_deserialization_valid_data(self):
        new_data = {
            'instagram_comment_id': 'comment456',
            'post': self.post.id,
            'text': 'Awesome!',
            'username': 'another_user',
            'timestamp': timezone.now(),
        }
        serializer = CommentSerializer(data=new_data)
        assert serializer.is_valid() is True


class TestCommentCreateSerializer(TestCase):
    def test_valid_text(self):
        serializer = CommentCreateSerializer(data={'text': 'Valid comment'})
        assert serializer.is_valid() is True
        assert serializer.validated_data['text'] == 'Valid comment'

    def test_text_stripping(self):
        serializer = CommentCreateSerializer(data={'text': '  spaced comment  '})
        assert serializer.is_valid() is True
        assert serializer.validated_data['text'] == 'spaced comment'

    def test_empty_text(self):
        serializer = CommentCreateSerializer(data={'text': ''})
        assert serializer.is_valid() is False
        assert 'text' in serializer.errors

    def test_text_too_long(self):
        long_text = 'a' * 1001
        serializer = CommentCreateSerializer(data={'text': long_text})
        assert serializer.is_valid() is False
        assert 'text' in serializer.errors


class TestSyncResponseSerializer(TestCase):
    def test_valid_response(self):
        data = {
            'total_fetched': 10,
            'created': 5,
            'updated': 4,
            'failed': 1,
            'errors': [{'media_id': '123', 'error': 'Failed'}]
        }
        serializer = SyncResponseSerializer(data=data)
        assert serializer.is_valid() is True

    def test_invalid_response_missing_fields(self):
        data = {'total_fetched': 10}
        serializer = SyncResponseSerializer(data=data)
        assert serializer.is_valid() is False
        assert 'created' in serializer.errors
        assert 'updated' in serializer.errors


class TestPostDetailSerializer(TestCase):
    def setUp(self):
        self.post = Post.objects.create(instagram_post_id='123456',caption='Test post',media_type='IMAGE',
                                        media_url='https://test.com/image.jpg',permalink='https://instagram.com/p/123456',
                                        username='test_user',timestamp=timezone.now(),)
        
        Comment.objects.create(instagram_comment_id='comment1',post=self.post,
                               text='First comment',username='user1',timestamp=timezone.now(),)
        
        Comment.objects.create(instagram_comment_id='comment2',post=self.post,
                               text='Second comment',username='user2',timestamp=timezone.now(),)
        

    def test_serializer_includes_comments(self):
        serializer = PostDetailSerializer(instance=self.post)
        assert 'comments' in serializer.data
        assert len(serializer.data['comments']) == 2