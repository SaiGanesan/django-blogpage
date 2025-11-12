"""
URL configuration for blog_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from blog_app import views   # 👈 Importing views directly
from blog_app.views import (
    RegisterView,
    LoginView,
    PostView,
    SinglePostView,
    LikePostView,
    CommentView,
    FeaturedPostsView,
    NotificationView,
    ProfileView
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication Endpoints
    path('api/register/', RegisterView.as_view(), name='register'),
    path('api/login/', LoginView.as_view(), name='login'),

    # Blog Posts
    path('api/posts/', PostView.as_view(), name='get_all_posts'),
    path('api/posts/create/', PostView.as_view(), name='create_post'),
    path('api/posts/<int:post_id>/', SinglePostView.as_view(), name='get_single_post'),
    path('api/posts/<int:post_id>/update/', SinglePostView.as_view(), name='update_post'),
    path('api/posts/<int:post_id>/delete/', SinglePostView.as_view(), name='delete_post'),

    # Comments
    path('api/posts/<int:post_id>/comments/', CommentView.as_view(), name='get_comments'),
    path('api/posts/<int:post_id>/comments/add/', CommentView.as_view(), name='add_comment'),

    # Likes
    path('api/posts/<int:post_id>/like/', LikePostView.as_view(), name='like_post'),

    # Featured Posts
    path('api/posts/featured/', FeaturedPostsView.as_view(), name='featured_posts'),

    # Notifications
    path('api/notifications/', NotificationView.as_view(), name='get_notifications'),

    #profile
    path('api/profile/', ProfileView.as_view(), name='profile'),
]
