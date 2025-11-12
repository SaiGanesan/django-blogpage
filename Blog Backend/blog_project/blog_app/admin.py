from django.contrib import admin
from .models import Post, Comment, Notification

# ---------------------------
# Post Admin
# ---------------------------
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'author', 'featured', 'view_count', 'like_count', 'created_at')
    list_filter = ('featured', 'created_at', 'author')
    search_fields = ('title', 'content', 'author__username')
    ordering = ('-created_at',)
    readonly_fields = ('view_count', 'like_count', 'reading_time', 'created_at', 'updated_at')
    list_editable = ('featured',)

# ---------------------------
# Comment Admin
# ---------------------------
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'post', 'short_text', 'created_at')
    search_fields = ('user__username', 'post__title', 'text')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')

    def short_text(self, obj):
        return obj.text[:50] + ('...' if len(obj.text) > 50 else '')
    short_text.short_description = 'Comment Text'

# ---------------------------
# Notification Admin
# ---------------------------
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'message', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at', 'user')
    search_fields = ('user__username', 'message')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'message')
    list_editable = ('is_read',)
