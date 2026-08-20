from django.contrib import admin
from .models import Profile, Category, Tag, Post, Comment, Like, Bookmark, Follow

admin.site.register(Profile)
admin.site.register(Tag)
admin.site.register(Like)
admin.site.register(Bookmark)
admin.site.register(Follow)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'status', 'created_at')
    list_filter = ('status', 'created_at', 'author')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('author', 'post', 'created_at')
    list_filter = ('created_at',)
