import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Video


def _safe_delete_file(video_file):
    if not video_file:
        return
    try:
        file_path = video_file.path
        video_file.close()
        if os.path.isfile(file_path):
            os.remove(file_path)
    except PermissionError:
        pass


def home(request):
  query = request.GET.get("q", "").strip()
  category = request.GET.get("category", "").strip()
  sort_by = request.GET.get("sort", "newest").strip()

  videos = Video.objects.all()

  if query:
    videos = videos.filter(
        Q(video_name__icontains=query) | Q(description__icontains=query)
    )
  if category:
    videos = videos.filter(category__iexact=category)

  if sort_by == "oldest":
    videos = videos.order_by("uploaded_at")
  elif sort_by == "title":
    videos = videos.order_by("video_name")
  else:
    videos = videos.order_by("-uploaded_at")

  categories = Video.objects.values_list("category", flat=True).distinct()
  return render(
      request,
      "home.html",
      {
          "videos": videos,
          "categories": [c for c in categories if c],
          "selected_category": category,
          "query": query,
          "sort_by": sort_by,
          "total_count": Video.objects.count(),
      },
  )


def videos_detail(request, pk):
    video = get_object_or_404(Video, pk=pk)
    related_videos = Video.objects.exclude(pk=pk).order_by('-uploaded_at')[:4]
    return render(request, 'videos_detail.html', {
        'video': video,
        'related_videos': related_videos
    })


@login_required
def upload_video(request):
    if request.method == 'POST':
        video_name = request.POST.get('video_name', '').strip()
        description = request.POST.get('description', '').strip()
        category = request.POST.get('category', '').strip()
        video_file = request.FILES.get('video_file')

        if video_name and video_file:
            Video.objects.create(
                user=request.user,
                video_name=video_name,
                description=description,
                category=category,
                video_file=video_file
            )
            messages.success(request, 'Video uploaded successfully!')
            return redirect('home')
        else:
            messages.error(request, 'Please provide both a video title and file.')
    return render(request, 'upload.html')


@login_required
def edit_video(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if video.user and video.user != request.user:
        messages.error(request, 'You do not have permission to edit this video.')
        return redirect('home')

    if request.method == 'POST':
        video_name = request.POST.get('video_name', '').strip()
        description = request.POST.get('description', '').strip()
        category = request.POST.get('category', '').strip()
        new_video_file = request.FILES.get('video_file')

        if video_name:
            if not video.user:
                video.user = request.user
            video.video_name = video_name
            video.description = description
            video.category = category
            if new_video_file:
                old_file = video.video_file
                video.video_file = new_video_file
                video.save()
                _safe_delete_file(old_file)
            else:
                video.save()
            messages.success(request, 'Video updated successfully!')
            return redirect('home')
        else:
            messages.error(request, 'Video title cannot be empty.')
    return render(request, 'edit_video.html', {'video': video})


@login_required
def my_videos(request):
    videos = Video.objects.filter(Q(user=request.user) | Q(user__isnull=True)).order_by('-uploaded_at')
    return render(request, 'my_videos.html', {'videos': videos})


@login_required
def delete_video(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if video.user and video.user != request.user:
        messages.error(request, 'You do not have permission to delete this video.')
        return redirect('home')

    if request.method == 'POST':
        video_file = video.video_file
        video.delete()
        _safe_delete_file(video_file)
        messages.success(request, 'Video deleted successfully.')
    return redirect('home')


@login_required
def delete_multiple_videos(request):
    if request.method == 'POST':
        video_ids = request.POST.getlist('video_ids')
        if video_ids:
            videos = list(
                Video.objects.filter(pk__in=video_ids).filter(
                    Q(user=request.user) | Q(user__isnull=True)
                )
            )
            count = len(videos)
            files_to_remove = [v.video_file for v in videos]
            Video.objects.filter(pk__in=[v.pk for v in videos]).delete()
            for f in files_to_remove:
                _safe_delete_file(f)
            messages.success(request, f'{count} video(s) deleted successfully.')
        else:
            messages.error(request, 'No videos selected.')
    return redirect('home')


@login_required
def profile(request):
    total_videos = Video.objects.filter(Q(user=request.user) | Q(user__isnull=True)).count()
    return render(request, 'profile.html', {'total_videos': total_videos})


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return redirect('home')
    return render(request, 'register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')