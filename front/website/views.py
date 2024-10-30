# views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Video
from .forms import SignUpForm
from django.utils import timezone

from app.preprocess_video import get_audio, get_transcript 

def home(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "You have been logged in!")
            return redirect('upload_video')
        else:
            messages.error(request, "Login failed. Please try again.")
            return redirect('home')
    return render(request, 'home.html')

@login_required
def upload_video(request):
    if request.method == 'POST' and request.FILES['video_file']:
        video_file = request.FILES['video_file']
        Video.objects.create(user=request.user, video_file=video_file, uploaded_at=timezone.now())
        messages.success(request, "Video uploaded successfully!")
        get_audio("media/videos/" + video_file.name, "media/audios/" + video_file.name[:-4] + ".mp3")
        return redirect('progress')
    return render(request, 'upload_video.html')

@login_required
def progress(request):
    videos = Video.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'progress.html', {'videos': videos})

def logout_user(request):
    logout(request)
    messages.success(request, "You have been logged out!")
    return redirect('home')

def register_user(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, "Successfully registered!")
            return redirect('upload_video')
    else:
        form = SignUpForm()
    return render(request, 'register.html', {'form': form})
