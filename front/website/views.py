# views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import *
from .forms import SignUpForm
from django.utils import timezone
import time
from core.process_video import analyse_video
from core.save_result import save_results
from .apps import WebsiteConfig
import pickle
import json
from django.shortcuts import get_object_or_404
from .helpers import get_models_with_scores, get_emotion_totals, get_video_details


def home(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "You have been logged in!")
            return redirect('home')
        else:
            messages.error(request, "Login failed. Please try again.")
            return redirect('home')
    return render(request, 'home.html')


@login_required
@user_passes_test(lambda user: user.is_staff)
def view_result(request):
    with open('consolidated_result.pkl', 'rb') as file:
        result = pickle.load(file)
    return render(request, "result.html", {'result': result})

@login_required
def upload_video(request):
    if request.method == 'POST':
        # Check if 'video_file' exists in the request
        if 'video_file' not in request.FILES:
            messages.error(request, "No video file provided.")
            return render(request, 'upload_video.html')

        video_file = request.FILES['video_file']

        # Validate file type (optional, depending on your requirements)
        if not video_file.name.endswith('.mp4'):
            messages.error(request, "Only MP4 files are accepted.")
            return render(request, 'upload_video.html')

        # Create the Video instance
        video = Video.objects.create(user=request.user, video_file=video_file, uploaded_at=timezone.now())

        # Start the video analysis
        start = time.time()
        consolidated_result = analyse_video(video_file.name, WebsiteConfig.analysis_models)
        end = time.time()

        # Check for errors in the analysis result
        if 'error' in consolidated_result:
            messages.error(request, "Error: " + consolidated_result['error'])
            return render(request, 'upload_video.html')

        print("Total time taken: ", end - start)

        # Save the results to the database
        save_results(consolidated_result, video)
        messages.success(request, "Results generated successfully!")
        
        return render(request, "result.html", {'result': consolidated_result})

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
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'register.html', {'form': form})



@login_required
def plot_progress(request):
    user = request.user

    # Get data using helper functions
    data_json = get_models_with_scores(user)
    emotion_data_json = get_emotion_totals(user)

    # Fetch user videos
    videos = Video.objects.filter(user=user).values('id', 'uploaded_at')

    return render(request, 'history_graphs.html', {
        'data_json': data_json, 
        'emotion_data_json': emotion_data_json,
        'videos': videos  # Pass the list of videos to the template
    })

@login_required
def video_details(request):
    if request.method == 'POST':
        video_id = request.POST.get('video_id')

        video_data = get_video_details(video_id)

        return render(request, "result_per_video.html", {'result': video_data})