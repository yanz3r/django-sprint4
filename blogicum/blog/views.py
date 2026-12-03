"""Представления приложения blog."""
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import CommentForm, PostForm, UserEditForm
from .models import Category, Comment, Post

User = get_user_model()

PAGE_SIZE = 10


def published_posts():
    """Вернуть queryset опубликованных публикаций."""
    return Post.objects.filter(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now(),
    )


class IndexView(ListView):
    """Главная страница с опубликованными публикациями."""

    model = Post
    template_name = 'blog/index.html'
    paginate_by = PAGE_SIZE

    def get_queryset(self):
        return published_posts().select_related(
            'author', 'category', 'location',
        )


class CategoryPostsView(ListView):
    """Публикации выбранной категории."""

    model = Post
    template_name = 'blog/category.html'
    paginate_by = PAGE_SIZE

    def get_category(self):
        """Вернуть опубликованную категорию по слагу."""
        return get_object_or_404(
            Category,
            slug=self.kwargs['category_slug'],
            is_published=True,
        )

    def get_queryset(self):
        return published_posts().filter(
            category=self.get_category(),
        ).select_related('author', 'category', 'location')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.get_category()
        return context


class ProfileView(ListView):
    """Страница пользователя со всеми его публикациями."""

    model = Post
    template_name = 'blog/profile.html'
    paginate_by = PAGE_SIZE

    def get_profile(self):
        """Вернуть пользователя по имени."""
        return get_object_or_404(
            User, username=self.kwargs['username'],
        )

    def get_queryset(self):
        return Post.objects.filter(
            author=self.get_profile(),
        ).select_related('author', 'category', 'location')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = self.get_profile()
        return context


class PostDetailView(DetailView):
    """Страница отдельной публикации."""

    model = Post
    template_name = 'blog/detail.html'
    pk_url_kwarg = 'post_id'

    def get_queryset(self):
        queryset = Post.objects.select_related(
            'author', 'category', 'location',
        )
        if self.request.user.is_authenticated:
            return queryset.filter(
                Q(
                    is_published=True,
                    category__is_published=True,
                    pub_date__lte=timezone.now(),
                )
                | Q(author=self.request.user)
            ).distinct()
        return queryset.filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now(),
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = self.object.comments.select_related('author')
        context['form'] = CommentForm()
        return context


class PostCreateView(LoginRequiredMixin, CreateView):
    """Создание публикации."""

    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user.username},
        )


class AuthorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Разрешать действия с объектом только его автору."""

    def test_func(self):
        return self.get_object().author == self.request.user

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return redirect(self.get_denied_redirect_url())
        return super().handle_no_permission()

    def get_denied_redirect_url(self):
        raise NotImplementedError


class PostUpdateView(AuthorRequiredMixin, UpdateView):
    """Редактирование публикации."""

    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def get_denied_redirect_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.kwargs['post_id']},
        )

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.object.pk},
        )


class PostDeleteView(AuthorRequiredMixin, DeleteView):
    """Удаление публикации."""

    model = Post
    template_name = 'blog/create.html'
    form_class = PostForm
    pk_url_kwarg = 'post_id'
    success_url = reverse_lazy('blog:index')

    def post(self, request, *args, **kwargs):
        return self.delete(request, *args, **kwargs)

    def get_denied_redirect_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.kwargs['post_id']},
        )


def render_post_detail(request, post):
    """Отрисовать страницу публикации с формой комментария."""
    return render(
        request,
        'blog/detail.html',
        {
            'post': post,
            'comments': post.comments.select_related('author'),
            'form': CommentForm(),
        },
    )


class AddCommentView(LoginRequiredMixin, View):
    """Добавление комментария к публикации."""

    def post(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
            return redirect('blog:post_detail', post_id=post_id)
        return render(
            request,
            'blog/detail.html',
            {
                'post': post,
                'comments': post.comments.select_related('author'),
                'form': form,
            },
        )


class CommentAuthorMixin(AuthorRequiredMixin):
    """Проверять автора комментария и существование публикации."""

    def get_queryset(self):
        return Comment.objects.filter(
            post_id=self.kwargs['post_id'],
        )

    def get_denied_redirect_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.kwargs['post_id']},
        )


class EditCommentView(CommentAuthorMixin, UpdateView):
    """Редактирование комментария."""

    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'
    context_object_name = 'comment'

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.kwargs['post_id']},
        )


class DeleteCommentView(CommentAuthorMixin, DeleteView):
    """Удаление комментария."""

    model = Comment
    template_name = 'blog/comment.html'
    context_object_name = 'comment'

    def post(self, request, *args, **kwargs):
        return self.delete(request, *args, **kwargs)

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.kwargs['post_id']},
        )


class EditProfileView(LoginRequiredMixin, UpdateView):
    """Редактирование профиля текущего пользователя."""

    model = User
    form_class = UserEditForm
    template_name = 'blog/user.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user.username},
        )


class SignUpView(CreateView):
    """Регистрация нового пользователя."""

    form_class = UserCreationForm
    template_name = 'registration/registration_form.html'
    success_url = reverse_lazy('login')
