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
    if request.method == 'POST' and request.FILES['video_file']:
        video_file = request.FILES['video_file']
        video = Video.objects.create(user=request.user, video_file=video_file, uploaded_at=timezone.now())

        start = time.time()
        consolidated_result = analyse_video(video_file.name, WebsiteConfig.analysis_models)
        end = time.time()

        if 'error' in consolidated_result:
            messages.error(request, "Error: " + consolidated_result['error'])
            return render(request, 'upload_video.html')
        
        print("Total time taken: ", end - start)
        print()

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

    models_with_scores = {
        'Video': list(Video.objects.filter(user=user).values('final_score', 'uploaded_at')),
        'DisfluencySummary': list(DisfluencySummary.objects.filter(video_file__user=user).values('score', 'video_file__uploaded_at')),
        'GrammarSummary': list(GrammarSummary.objects.filter(video_file__user=user).values('score', 'video_file__uploaded_at')),
        'HandGestureSummary': list(HandGestureSummary.objects.filter(video_file__user=user).values('score', 'video_file__uploaded_at')),
        'PostureSummary': list(PostureSummary.objects.filter(video_file__user=user).values('score', 'video_file__uploaded_at')),
        'SpeechEmotionSummary': list(SpeechEmotionSummary.objects.filter(video_file__user=user).values('nervousness_score', 'video_file__uploaded_at')),
    }

    data_json = json.dumps(models_with_scores, default=str) 

    facial_emotions = FacialEmotionSummary.objects.filter(video_file__user=user)
    facial_emotion_totals = {
        'Anger': sum(fe.num_anger for fe in facial_emotions),
        'Neutral': sum(fe.num_neutral for fe in facial_emotions),
        'Surprise': sum(fe.num_surprise for fe in facial_emotions),
        'Fear': sum(fe.num_fear for fe in facial_emotions),
        'Happy': sum(fe.num_happy for fe in facial_emotions),
        'Sad': sum(fe.num_sad for fe in facial_emotions),
        'Contempt': sum(fe.num_contempt for fe in facial_emotions),
        'Disgust': sum(fe.num_disgust for fe in facial_emotions),
    }

    speech_emotions = SpeechEmotionSummary.objects.filter(video_file__user=user)
    speech_emotion_totals = {
        'Anger': sum(se.num_anger for se in speech_emotions),
        'Calm': sum(se.num_calm for se in speech_emotions),
        'Excited': sum(se.num_excited for se in speech_emotions),
        'Fear': sum(se.num_fear for se in speech_emotions),
        'Happy': sum(se.num_happy for se in speech_emotions),
        'Sad': sum(se.num_sad for se in speech_emotions),
    }

    emotion_data_json = json.dumps({
        'FacialEmotionSummary': facial_emotion_totals,
        'SpeechEmotionSummary': speech_emotion_totals,
    }, default=str)

    return render(request, 'history_graphs.html', {'data_json': data_json, 'emotion_data_json': emotion_data_json})
