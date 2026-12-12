"""Вьюсеты приложения API."""

from django.shortcuts import get_object_or_404
from rest_framework import filters, mixins, permissions, viewsets
from rest_framework.pagination import LimitOffsetPagination

from posts.models import Follow, Group, Post

from .permissions import IsAuthorOrReadOnly
from .serializers import (
    CommentSerializer,
    FollowSerializer,
    GroupSerializer,
    PostSerializer,
)


class AuthorModelViewSet(viewsets.ModelViewSet):
    """Базовый вьюсет объектов с автором."""

    permission_classes = (
        permissions.IsAuthenticatedOrReadOnly,
        IsAuthorOrReadOnly,
    )


class PostViewSet(AuthorModelViewSet):
    """Вьюсет публикаций."""

    queryset = Post.objects.select_related('author').order_by('id')
    serializer_class = PostSerializer
    pagination_class = LimitOffsetPagination

    def perform_create(self, serializer):
        """Сохранить публикацию с указанием автора."""
        serializer.save(author=self.request.user)


class CommentViewSet(AuthorModelViewSet):
    """Вьюсет комментариев."""

    serializer_class = CommentSerializer

    def get_post(self):
        """Получить публикацию или вернуть ошибку 404."""
        return get_object_or_404(
            Post,
            pk=self.kwargs['post_id'],
        )

    def get_queryset(self):
        """Получить комментарии конкретной публикации."""
        return self.get_post().comments.select_related('author')

    def perform_create(self, serializer):
        """Сохранить комментарий с указанием автора и публикации."""
        serializer.save(
            author=self.request.user,
            post=self.get_post(),
        )


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    """Вьюсет сообществ."""

    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = (permissions.AllowAny,)


class FollowViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    """Вьюсет подписок."""

    serializer_class = FollowSerializer
    permission_classes = (permissions.IsAuthenticated,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ('following__username',)

    def get_queryset(self):
        """Получить подписки текущего пользователя."""
        return Follow.objects.filter(
            user=self.request.user,
        ).select_related('user', 'following')

    def perform_create(self, serializer):
        """Создать подписку от имени текущего пользователя."""
        serializer.save(user=self.request.user)
