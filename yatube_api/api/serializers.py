"""Сериализаторы приложения API."""

from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from posts.models import Comment, Follow, Group, Post

User = get_user_model()


class AuthorModelSerializer(serializers.ModelSerializer):
    """Базовый сериализатор объектов с автором."""

    author = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True,
    )


class PostSerializer(AuthorModelSerializer):
    """Сериализатор публикаций."""

    class Meta:
        """Настройки сериализатора публикаций."""

        model = Post
        fields = (
            'id',
            'author',
            'text',
            'pub_date',
            'image',
            'group',
        )


class CommentSerializer(AuthorModelSerializer):
    """Сериализатор комментариев."""

    class Meta:
        """Настройки сериализатора комментариев."""

        model = Comment
        fields = (
            'id',
            'author',
            'text',
            'created',
            'post',
        )
        read_only_fields = ('post',)


class GroupSerializer(serializers.ModelSerializer):
    """Сериализатор сообществ."""

    class Meta:
        """Настройки сериализатора сообществ."""

        model = Group
        fields = (
            'id',
            'title',
            'slug',
            'description',
        )


class FollowSerializer(serializers.ModelSerializer):
    """Сериализатор подписок."""

    user = serializers.SlugRelatedField(
        slug_field='username',
        read_only=True,
        default=serializers.CurrentUserDefault(),
    )
    following = serializers.SlugRelatedField(
        slug_field='username',
        queryset=User.objects.all(),
    )

    class Meta:
        """Настройки сериализатора подписок."""

        model = Follow
        fields = ('user', 'following')
        validators = (
            UniqueTogetherValidator(
                queryset=Follow.objects.all(),
                fields=('user', 'following'),
                message='Вы уже подписаны на этого пользователя.',
            ),
        )

    def validate_following(self, value):
        """Проверить отсутствие подписки на самого себя."""
        if self.context['request'].user == value:
            raise serializers.ValidationError(
                'Нельзя подписаться на самого себя.'
            )
        return value
