from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
import json
from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm, PostForm, CommentForm
from .models import Post, Comment, Like, Bookmark, Follow, Category, Tag
from django.contrib.auth.models import User
from django.template.loader import render_to_string

def is_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'

def home(request):
    query = request.GET.get('q', '')
    posts = Post.objects.filter(status='published').select_related(
        'author', 'author__profile', 'category'
    ).prefetch_related('tags').order_by('-created_at')

    if query:
        posts = posts.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(author__username__icontains=query) |
            Q(category__name__icontains=query)
        ).distinct()

    paginator = Paginator(posts, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {'posts': page_obj, 'page_obj': page_obj, 'query': query}
    return render(request, 'blog/home.html', context)

def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, status='published')
    post.views += 1
    post.save()
    comments = post.comments.select_related('author', 'author__profile').all()
    is_liked = False
    is_bookmarked = False
    
    if request.user.is_authenticated:
        is_liked = Like.objects.filter(post=post, user=request.user).exists()
        is_bookmarked = Bookmark.objects.filter(post=post, user=request.user).exists()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            if is_ajax(request):
                return JsonResponse({'success': False, 'error': 'You must be logged in to comment.'}, status=403)
            return redirect('login')
            
        c_form = CommentForm(request.POST)
        if c_form.is_valid():
            comment = c_form.save(commit=False)
            comment.author = request.user
            comment.post = post
            comment.save()
            
            if is_ajax(request):
                # Return the new comment HTML to be prepended dynamically
                return JsonResponse({
                    'success': True,
                    'message': 'Your comment has been added.',
                    'comment_html': f'''
                    <div class="d-flex mb-4 animate-fade-in new-comment">
                        <img src="{comment.author.profile.image.url}" class="rounded-circle me-3 border shadow-sm" width="45" height="45" style="object-fit: cover;">
                        <div class="flex-grow-1 bg-body-tertiary p-3 rounded-4 shadow-sm">
                            <div class="d-flex justify-content-between align-items-center mb-2">
                                <strong class="fs-6">{comment.author.username}</strong>
                                <small class="text-muted"><i class="bi bi-clock"></i> Just now</small>
                            </div>
                            <p class="mb-0 text-break">{comment.content}</p>
                        </div>
                    </div>
                    ''',
                    'count': post.comments.count()
                })
                
            messages.success(request, 'Your comment has been added.')
            return redirect('post-detail', slug=post.slug)
        else:
            if is_ajax(request):
                return JsonResponse({'success': False, 'error': 'Invalid comment data.'}, status=400)
    else:
        c_form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'c_form': c_form,
        'is_liked': is_liked,
        'is_bookmarked': is_bookmarked,
    }
    return render(request, 'blog/post_detail.html', context)

@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            form.save_m2m() # For tags
            if is_ajax(request):
                return JsonResponse({'success': True, 'redirect_url': post.get_absolute_url(), 'message': 'Post created successfully!'})
            messages.success(request, 'Your post has been created!')
            return redirect('post-detail', slug=post.slug)
        else:
            if is_ajax(request):
                return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    else:
        form = PostForm()
    return render(request, 'blog/post_form.html', {'form': form, 'title': 'Create Post'})

@login_required
def post_update(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            if is_ajax(request):
                return JsonResponse({'success': True, 'redirect_url': post.get_absolute_url(), 'message': 'Post updated successfully!'})
            messages.success(request, 'Your post has been updated!')
            return redirect('post-detail', slug=post.slug)
        else:
            if is_ajax(request):
                return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    else:
        form = PostForm(instance=post)
    return render(request, 'blog/post_form.html', {'form': form, 'title': 'Update Post'})

@login_required
def post_delete(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)
    if request.method == 'POST':
        post.delete()
        if is_ajax(request):
            return JsonResponse({'success': True, 'redirect_url': '/'})
        messages.success(request, 'Your post has been deleted!')
        return redirect('blog-home')
    return render(request, 'blog/post_confirm_delete.html', {'post': post})

@login_required
def like_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
        msg = 'Post unliked.'
        is_liked = False
    else:
        msg = 'Post liked.'
        is_liked = True
        
    if is_ajax(request):
        return JsonResponse({'success': True, 'is_liked': is_liked, 'count': post.likes.count(), 'message': msg})
        
    if not created:
        messages.info(request, msg)
    else:
        messages.success(request, msg)
    return redirect('post-detail', slug=slug)

@login_required
def bookmark_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    bookmark, created = Bookmark.objects.get_or_create(user=request.user, post=post)
    if not created:
        bookmark.delete()
        msg = 'Bookmark removed.'
        is_bookmarked = False
    else:
        msg = 'Post bookmarked.'
        is_bookmarked = True
        
    if is_ajax(request):
        return JsonResponse({'success': True, 'is_bookmarked': is_bookmarked, 'message': msg})
        
    if not created:
        messages.info(request, msg)
    else:
        messages.success(request, msg)
    return redirect('post-detail', slug=slug)

@login_required
def follow_user(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    if request.user == user_to_follow:
        if is_ajax(request):
            return JsonResponse({'success': False, 'error': "You cannot follow yourself."})
        messages.warning(request, "You cannot follow yourself.")
        return redirect('blog-home')
        
    follow, created = Follow.objects.get_or_create(follower=request.user, following=user_to_follow)
    if not created:
        follow.delete()
        msg = f'You unfollowed {user_to_follow.username}.'
        is_following = False
    else:
        msg = f'You are now following {user_to_follow.username}.'
        is_following = True
        
    if is_ajax(request):
        return JsonResponse({'success': True, 'is_following': is_following, 'message': msg})
        
    if not created:
        messages.info(request, msg)
    else:
        messages.success(request, msg)
    return redirect('blog-home')

@login_required
def ajax_create_category(request):
    if request.method == 'POST' and is_ajax(request):
        try:
            data = json.loads(request.body)
            name = data.get('name', '').strip()
            if name:
                cat, created = Category.objects.get_or_create(name=name)
                return JsonResponse({'success': True, 'id': cat.id, 'name': cat.name})
            return JsonResponse({'success': False, 'error': 'Invalid name'}, status=400)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    return JsonResponse({'success': False}, status=400)

@login_required
def ajax_create_tag(request):
    if request.method == 'POST' and is_ajax(request):
        try:
            data = json.loads(request.body)
            name = data.get('name', '').strip().lower()
            if name:
                tag, created = Tag.objects.get_or_create(name=name)
                return JsonResponse({'success': True, 'id': tag.id, 'name': tag.name})
            return JsonResponse({'success': False, 'error': 'Invalid name'}, status=400)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    return JsonResponse({'success': False}, status=400)

def register(request):
    if request.user.is_authenticated:
        return redirect('blog-home')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Account created for {user.username}! You are now logged in.')
            login(request, user)
            return redirect('blog-home')
    else:
        form = UserRegisterForm()
    return render(request, 'blog/register.html', {'form': form})

def user_login(request):
    if request.user.is_authenticated:
        return redirect('blog-home')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('blog-home')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'blog/login.html', {'form': form})

def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

@login_required
def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)
    
    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'blog/profile.html', context)
