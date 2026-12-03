"""Регистрация моделей в административной панели."""
from django.contrib import admin

from .models import Category, Comment, Location, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Администрирование категорий."""

    list_display = ('title', 'slug', 'is_published', 'created_at')
    list_filter = ('is_published',)
    search_fields = ('title', 'slug')


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    """Администрирование местоположений."""

    list_display = ('name', 'is_published', 'created_at')
    list_filter = ('is_published',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Администрирование публикаций."""

    list_display = (
        'title', 'author', 'category', 'pub_date', 'is_published',
    )
    list_filter = ('is_published', 'category', 'location')
    search_fields = ('title', 'text')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Администрирование комментариев."""

    list_display = ('text', 'author', 'post', 'created_at')
    search_fields = ('text',)
