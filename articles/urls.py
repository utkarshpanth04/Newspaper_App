from django.urls import path
from .views import (
    HomePageView,
    ArticleDetailView,
    ArticleCreateView,
    ArticleUpdateView,
    ArticleDeleteView,
    CommentCreateView,
)

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),
    path("article/<int:pk>/", ArticleDetailView.as_view(), name="article_detail"),
    path("article/new/", ArticleCreateView.as_view(), name="article_new"),
    path("article/<int:pk>/edit/", ArticleUpdateView.as_view(), name="article_edit"),
    path("article/<int:pk>/delete/", ArticleDeleteView.as_view(), name="article_delete"),
    path("article/<int:pk>/comment/", CommentCreateView.as_view(), name="comment_new"),
]