"""Головные маршруты проекта Blogicum."""
from django.contrib import admin
from django.urls import include, path

from blog.views import SignUpView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')),
    path(
        'auth/registration/',
        SignUpView.as_view(),
        name='registration',
    ),
    path('', include('blog.urls')),
    path('', include('pages.urls')),
]

handler404 = 'pages.views.page_not_found'
handler500 = 'pages.views.server_error'
