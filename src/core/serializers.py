from rest_framework import serializers
from core.models import Post, Comment


class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ['id','instagram_post_id','caption','media_type','media_url',
                  'permalink','username','timestamp','created_at','updated_at',]
        
        read_only_fields = ['id', 'created_at', 'updated_at']


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id','instagram_comment_id','post','text','username','timestamp','created_at',]
        
        read_only_fields = ['id', 'instagram_comment_id', 'created_at']


class CommentCreateSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=1000, min_length=1)
    
    def validate_text(self, value):
        return value.strip()
    
    
class SyncResponseSerializer(serializers.Serializer):
    total_fetched = serializers.IntegerField()
    created = serializers.IntegerField()
    updated = serializers.IntegerField()
    failed = serializers.IntegerField()
    errors = serializers.ListField(child=serializers.DictField(), required=False)
    

class PostDetailSerializer(PostSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    
    class Meta(PostSerializer.Meta):
        fields = PostSerializer.Meta.fields + ['comments']