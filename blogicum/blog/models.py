"""Модели приложения blog."""
from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone

User = get_user_model()


class Category(models.Model):
    """Категория публикаций."""

    title = models.CharField('заголовок', max_length=256)
    description = models.TextField('описание')
    slug = models.SlugField('идентификатор', unique=True)
    is_published = models.BooleanField('опубликовано', default=True)
    created_at = models.DateTimeField('дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'категории'
        ordering = ('title',)

    def __str__(self):
        return self.title


class Location(models.Model):
    """Место, где произошло событие публикации."""

    name = models.CharField('название', max_length=256)
    is_published = models.BooleanField('опубликовано', default=True)
    created_at = models.DateTimeField('дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'местоположение'
        verbose_name_plural = 'местоположения'
        ordering = ('name',)

    def __str__(self):
        return self.name


class Post(models.Model):
    """Публикация пользователя."""

    title = models.CharField('заголовок', max_length=256)
    text = models.TextField('текст')
    pub_date = models.DateTimeField('дата публикации', default=timezone.now)
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts',
        verbose_name='автор',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='posts',
        verbose_name='категория',
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        related_name='posts',
        null=True,
        blank=True,
        verbose_name='местоположение',
    )
    image = models.ImageField(
        'изображение',
        upload_to='posts_images',
        blank=True,
        null=True,
    )
    is_published = models.BooleanField('опубликовано', default=True)
    created_at = models.DateTimeField('дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'публикация'
        verbose_name_plural = 'публикации'
        ordering = ('-pub_date',)

    def __str__(self):
        return self.title

    @property
    def comment_count(self):
        """Вернуть количество комментариев к публикации."""
        return self.comments.count()


class Comment(models.Model):
    """Комментарий к публикации."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='публикация',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='автор',
    )
    text = models.TextField('текст')
    created_at = models.DateTimeField('дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'комментарий'
        verbose_name_plural = 'комментарии'
        ordering = ('created_at',)

    def __str__(self):
        return self.text[:30]
