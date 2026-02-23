from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import CursorPagination
from django.shortcuts import get_object_or_404
from django.utils import timezone
from core.models import Post, Comment
from core.serializers import PostSerializer, CommentSerializer, CommentCreateSerializer,SyncResponseSerializer, PostDetailSerializer
from core.services.sync_service import SyncService
from core.services.instagram_client import InstagramClient, InstagramAPIError
from core.errors import error_response


class PostCursorPagination(CursorPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50
    ordering = '-timestamp'


class SyncView(APIView):
    def post(self, request):
        try:
            service = SyncService()
            result = service.sync_all()
            serializer = SyncResponseSerializer(data=result)
            serializer.is_valid()
            
            if result.get('errors'):
                return Response(serializer.data, status=status.HTTP_207_MULTI_STATUS)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except InstagramAPIError as e:
            return error_response(
                f"Instagram error: {e.message}",
                e.status_code or 503)
        except Exception as e:
            return error_response("Sync failed", 500)


class PostListView(generics.ListAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    pagination_class = PostCursorPagination


class PostDetailView(generics.RetrieveAPIView):
    queryset = Post.objects.all()
    serializer_class = PostDetailSerializer


class CommentView(APIView):
    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        
        serializer = CommentCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'errors': serializer.errors}, status=400)
        
        try:
            client = InstagramClient()
            comment_response = client.post_comment(post.instagram_post_id,serializer.validated_data['text'])
            
            comment = Comment.objects.create(instagram_comment_id=comment_response['id'],post=post,
                                             text=serializer.validated_data['text'],username='current_user',timestamp=timezone.now())
            
            return Response(CommentSerializer(comment).data,status=status.HTTP_201_CREATED)
            
        except InstagramAPIError as e:
            if e.status_code == 404:
                return error_response('Post not found on Instagram', 404)
            elif e.status_code == 429:
                return error_response('Rate limited', 429)
            elif e.status_code in (401, 403):
                return error_response('Instagram auth error', 503)
            return error_response(f'Instagram error: {e.message}', e.status_code or 400)
        
        except Exception:
            return error_response('Failed to post comment', 500)