"""Модели приложения posts."""

from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class AuthoredTextModel(models.Model):
    """Абстрактная модель текста с автором."""

    text = models.TextField('Текст')
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='%(class)ss',
        verbose_name='Автор',
    )

    class Meta:
        """Настройки абстрактной модели."""

        abstract = True


class Group(models.Model):
    """Модель сообщества."""

    title = models.CharField(
        'Название',
        max_length=200,
    )
    slug = models.SlugField(
        'Идентификатор',
        max_length=50,
        unique=True,
    )
    description = models.TextField('Описание')

    class Meta:
        """Настройки модели сообщества."""

        verbose_name = 'Сообщество'
        verbose_name_plural = 'Сообщества'

    def __str__(self):
        """Вернуть название сообщества."""
        return self.title


class Post(AuthoredTextModel):
    """Модель публикации."""

    pub_date = models.DateTimeField(
        'Дата публикации',
        auto_now_add=True,
    )
    image = models.ImageField(
        'Изображение',
        upload_to='posts/',
        null=True,
        blank=True,
    )
    group = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        related_name='posts',
        verbose_name='Сообщество',
        null=True,
        blank=True,
    )

    class Meta:
        """Настройки модели публикации."""

        verbose_name = 'Публикация'
        verbose_name_plural = 'Публикации'

    def __str__(self):
        """Вернуть текст публикации."""
        return self.text


class Comment(AuthoredTextModel):
    """Модель комментария."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Публикация',
    )
    created = models.DateTimeField(
        'Дата добавления',
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        """Настройки модели комментария."""

        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'


class Follow(models.Model):
    """Модель подписки на пользователя."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name='Подписчик',
    )
    following = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subscribers',
        verbose_name='Автор подписки',
    )

    class Meta:
        """Настройки модели подписки."""

        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        constraints = [
            models.UniqueConstraint(
                fields=('user', 'following'),
                name='unique_follow',
            ),
            models.CheckConstraint(
                condition=~models.Q(user=models.F('following')),
                name='prevent_self_follow',
            ),
        ]
