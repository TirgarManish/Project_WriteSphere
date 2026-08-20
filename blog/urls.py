from django.urls import path
from . import views

urlpatterns = [
    path('index/', views.home, name='blog-home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('post/new/', views.post_create, name='post-create'),
    path('post/<slug:slug>/', views.post_detail, name='post-detail'),
    path('post/<slug:slug>/update/', views.post_update, name='post-update'),
    path('post/<slug:slug>/delete/', views.post_delete, name='post-delete'),
    path('post/<slug:slug>/like/', views.like_post, name='like-post'),
    path('post/<slug:slug>/bookmark/', views.bookmark_post, name='bookmark-post'),
    path('follow/<str:username>/', views.follow_user, name='follow-user'),
    path('ajax/category/create/', views.ajax_create_category, name='ajax-create-category'),
    path('ajax/tag/create/', views.ajax_create_tag, name='ajax-create-tag'),
]
