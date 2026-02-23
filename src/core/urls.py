from django.urls import path
from core import views

urlpatterns = [
    path('sync/', views.SyncView.as_view(), name='sync'),
    path('posts/', views.PostListView.as_view(), name='post-list'),
    path('posts/<int:pk>/', views.PostDetailView.as_view(), name='post-detail'),
    path('posts/<int:pk>/comment/', views.CommentView.as_view(), name='post-comment'),
]