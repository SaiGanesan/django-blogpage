import math
from datetime import timedelta
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.http import JsonResponse, QueryDict
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.db.models import F
from django.utils import timezone
from django.core.files.uploadedfile import InMemoryUploadedFile
import json
import jwt
from django.conf import settings
from .models import Post, Comment, Notification, Profile


# Helper: Generate JWT Token
def generate_jwt_token(user):
    payload = {
        'user_id': user.id,
        'username': user.username,
        'email': user.email,
        'exp': timezone.now() + timedelta(days=1),
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    return token


# Helper: Decode JWT Token
def decode_jwt_token(request):
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    token = auth_header.split(' ')[1]
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        return User.objects.get(id=payload['user_id'])
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, User.DoesNotExist):
        return None


# ✅ User Registration
@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(View):
    def post(self, request):
        data = json.loads(request.body)
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if not username or not email or not password:
            return JsonResponse({'error': 'Username, email and password are required'}, status=400)

        if User.objects.filter(username=username).exists():
            return JsonResponse({'error': 'Username already exists'}, status=400)
        if User.objects.filter(email=email).exists():
            return JsonResponse({'error': 'Email already exists'}, status=400)

        user = User.objects.create_user(username=username, email=email, password=password)
        return JsonResponse({
            'message': 'User registered successfully',
            'user_id': user.id,
            'username': user.username,
            'email': user.email
        })


# ✅ User Login
@method_decorator(csrf_exempt, name='dispatch')
class LoginView(View):
    def post(self, request):
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        user = authenticate(username=username, password=password)
        if user is None:
            return JsonResponse({'error': 'Invalid credentials'}, status=400)
        token = generate_jwt_token(user)
        return JsonResponse({'token': token, 'username': username, 'email': user.email})


# ✅ Create and Get Posts
@method_decorator(csrf_exempt, name='dispatch')
class PostView(View):
    def get(self, request):
        posts = Post.objects.all().order_by('-created_at')
        post_list = [{
            'id': p.id,
            'title': p.title,
            'author': p.author.username,
            'content': p.content,
            'reading_time': p.reading_time,
            'view_count': p.view_count,
            'like_count': p.like_count,
            'featured': p.featured,
            'created_at': p.created_at,
        } for p in posts]
        return JsonResponse({'posts': post_list})

    def post(self, request):
        user = decode_jwt_token(request)
        if not user:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        data = json.loads(request.body)
        title = data.get('title')
        content = data.get('content')

        if not title or not content:
            return JsonResponse({'error': 'Title and content are required'}, status=400)

        word_count = len(content.split())
        reading_time = math.ceil(word_count / 200)

        post = Post.objects.create(
            title=title,
            content=content,
            author=user,
            reading_time=f"{reading_time} min read"
        )
        return JsonResponse({'message': 'Post created', 'post_id': post.id})


# ✅ Single Post - View, Update, Delete
@method_decorator(csrf_exempt, name='dispatch')
class SinglePostView(View):
    def get(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        user = decode_jwt_token(request)

        if user:
            if not post.viewed_by.filter(id=user.id).exists():
                post.view_count = F('view_count') + 1
                post.save(update_fields=['view_count'])
                post.refresh_from_db()
                post.viewed_by.add(user)
        else:
            viewed_cookie = request.COOKIES.get(f"viewed_post_{post_id}")
            if not viewed_cookie:
                post.view_count = F('view_count') + 1
                post.save(update_fields=['view_count'])
                post.refresh_from_db()

        response_data = {
            'id': post.id,
            'title': post.title,
            'content': post.content,
            'author': post.author.username,
            'reading_time': post.reading_time,
            'view_count': post.view_count,
            'like_count': post.like_count,
            'created_at': post.created_at
        }

        response = JsonResponse(response_data)
        if not user:
            response.set_cookie(f"viewed_post_{post_id}", "true", max_age=86400)
        return response

    def put(self, request, post_id):
        user = decode_jwt_token(request)
        if not user:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        post = get_object_or_404(Post, id=post_id)
        if post.author != user:
            return JsonResponse({'error': 'Forbidden'}, status=403)

        data = json.loads(request.body)
        post.title = data.get('title', post.title)
        post.content = data.get('content', post.content)
        post.save()
        return JsonResponse({'message': 'Post updated successfully'})

    def delete(self, request, post_id):
        user = decode_jwt_token(request)
        if not user:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        post = get_object_or_404(Post, id=post_id)
        if post.author != user:
            return JsonResponse({'error': 'Forbidden'}, status=403)

        post.delete()
        return JsonResponse({'message': 'Post deleted successfully'})


# ✅ Like a Post
@method_decorator(csrf_exempt, name='dispatch')
class LikePostView(View):
    def post(self, request, post_id):
        user = decode_jwt_token(request)
        if not user:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        post = get_object_or_404(Post, id=post_id)
        post.like_count = F('like_count') + 1
        post.save(update_fields=['like_count'])

        Notification.objects.create(
            user=post.author,
            message=f"{user.username} liked your post '{post.title}'"
        )
        return JsonResponse({'message': 'Post liked'})


# ✅ Comment on Post
@method_decorator(csrf_exempt, name='dispatch')
class CommentView(View):
    def post(self, request, post_id):
        user = decode_jwt_token(request)
        if not user:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        data = json.loads(request.body)
        text = data.get('text')
        if not text:
            return JsonResponse({'error': 'Comment text is required'}, status=400)

        post = get_object_or_404(Post, id=post_id)
        Comment.objects.create(user=user, post=post, text=text)

        Notification.objects.create(
            user=post.author,
            message=f"{user.username} commented on your post '{post.title}'"
        )
        return JsonResponse({'message': 'Comment added'})

    def get(self, request, post_id):
        comments = Comment.objects.filter(post_id=post_id).order_by('-created_at')
        comment_list = [{
            'user': c.user.username,
            'text': c.text,
            'created_at': c.created_at
        } for c in comments]
        return JsonResponse({'comments': comment_list})


# ✅ Featured Posts
class FeaturedPostsView(View):
    def get(self, request):
        featured = Post.objects.filter(featured=True).order_by('-created_at')
        featured_list = [{
            'id': p.id,
            'title': p.title,
            'author': p.author.username,
            'view_count': p.view_count,
            'like_count': p.like_count,
        } for p in featured]
        return JsonResponse({'featured_posts': featured_list})


# ✅ Notifications
class NotificationView(View):
    def get(self, request):
        user = decode_jwt_token(request)
        if not user:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        notifs = Notification.objects.filter(user=user).order_by('-created_at')
        notif_list = [{'message': n.message, 'created_at': n.created_at} for n in notifs]
        return JsonResponse({'notifications': notif_list})


# ✅ User Profile View (View & Update)
@method_decorator(csrf_exempt, name='dispatch')
class ProfileView(View):
    def get(self, request):
        user = decode_jwt_token(request)
        if not user:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        profile, _ = Profile.objects.get_or_create(user=user)
        data = {
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'bio': profile.bio,
            'location': profile.location,
            'website': profile.website,
            'profile_picture': profile.profile_picture.url if profile.profile_picture else None,
        }
        return JsonResponse(data)

    def put(self, request):
        user = decode_jwt_token(request)
        if not user:
            return JsonResponse({'error': 'Unauthorized'}, status=401)

        profile, _ = Profile.objects.get_or_create(user=user)

        # ✅ Handle multipart PUT properly
        if request.content_type.startswith('multipart/form-data'):
            # Django doesn't parse PUT multipart automatically
            data = QueryDict(request.body)
            bio = data.get('bio')
            location = data.get('location')
            website = data.get('website')
            picture = request.FILES.get('profile_picture')
            first_name = data.get('first_name')
            last_name = data.get('last_name')
        else:
            try:
                data = json.loads(request.body.decode('utf-8'))
            except Exception:
                data = {}
            bio = data.get('bio')
            location = data.get('location')
            website = data.get('website')
            picture = None
            first_name = data.get('first_name')
            last_name = data.get('last_name')

        # ✅ Update user info
        if first_name is not None:
            user.first_name = first_name
        if last_name is not None:
            user.last_name = last_name
        user.save()

        # ✅ Update profile info
        if bio is not None:
            profile.bio = bio
        if location is not None:
            profile.location = location
        if website is not None:
            profile.website = website
        if picture:
            profile.profile_picture = picture
        profile.save()

        return JsonResponse({
            'message': 'Profile updated successfully',
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'bio': profile.bio,
            'location': profile.location,
            'website': profile.website,
            'profile_picture': profile.profile_picture.url if profile.profile_picture else None
        })
