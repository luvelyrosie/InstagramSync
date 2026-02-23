from django.db import models


class Post(models.Model):
    MEDIA_TYPES = (
        ('IMAGE', 'Image'),
        ('VIDEO', 'ideo'),
        ('CAROUSEL', 'Carousel'),
    )

    instagram_post_id = models.CharField(max_length=100, unique=True, db_index=True)
    caption = models.TextField(blank=True, null=True)
    media_type = models.CharField(max_length=20, choices=MEDIA_TYPES)
    media_url = models.URLField(max_length=500, blank=True, null=True)
    permalink = models.URLField(max_length=500)
    username = models.CharField(max_length=100)
    timestamp = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['instagram_post_id']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        return f"{self.username} - {self.timestamp.date()}"
    
    

class Comment(models.Model):
    instagram_comment_id = models.CharField(max_length=100, unique=True, db_index=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    text = models.TextField()
    username = models.CharField(max_length=100)
    timestamp = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['instagram_comment_id']),
            models.Index(fields=['post', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.username}: {self.text[:50]}"