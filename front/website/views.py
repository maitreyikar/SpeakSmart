# views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import *
from .forms import SignUpForm
from django.utils import timezone
import time
from django.db.models import Avg, Sum
from core.process_video import analyse_video
from core.save_result import save_results
from .apps import WebsiteConfig
import pickle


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

        if len(consolidated_result) == 0:
            messages.success(request, "Something went wrong.")
            return redirect('home')
        
        print("Total time taken: ", end - start)
        save_results(consolidated_result, video)


        messages.success(request, "Video uploaded successfully!")
        return render(request, "result.html", {'result': consolidated_result})
    
    return render(request, 'upload_video.html')


def logout_user(request):
    logout(request)
    messages.success(request, "You have been logged out!")
    return redirect('home')


@login_required
def progress(request):
    videos = Video.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'progress.html', {'videos': videos})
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
def user_progress(request):
    videos = Video.objects.filter(user=request.user).order_by('-uploaded_at')
    disfluency_data = DisfluencySummary.objects.filter(video_file__user=request.user).aggregate(
        avg_score=Avg('score'),
        total_interjection=Sum('num_interjection'),
        total_block=Sum('num_block'),
        total_prolongation=Sum('num_prolongation'),
        total_word_repetition=Sum('num_word_repetition'),
        total_sound_repetition=Sum('num_sound_repetition')
    )
    
    facial_emotion_data = FacialEmotionSummary.objects.filter(video_file__user=request.user).aggregate(
        anger=Sum('num_anger'),
        neutral=Sum('num_neutral'),
        surprise=Sum('num_surprise'),
        fear=Sum('num_fear'),
        happy=Sum('num_happy'),
        sad=Sum('num_sad'),
        contempt=Sum('num_contempt'),
        disgust=Sum('num_disgust')
    )
    
    
    context = {
        'videos': videos,
        'disfluency_data': disfluency_data,
        'facial_emotion_data': facial_emotion_data,
    }
    
    return render(request, 'progress.html', context)
