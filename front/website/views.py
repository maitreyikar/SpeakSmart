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
from django.http import JsonResponse
from django.shortcuts import get_object_or_404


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

    # Fetch user videos
    videos = Video.objects.filter(user=user).values('id', 'uploaded_at')  # Get video ID and any other required fields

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

    return render(request, 'history_graphs.html', {
        'data_json': data_json, 
        'emotion_data_json': emotion_data_json,
        'videos': videos  # Pass the list of videos to the template
    })

@login_required
def video_details(request):
    if request.method == 'POST':
        video_id = request.POST.get('video_id')
        
        # Fetch the video and related details in one query
        video = get_object_or_404(Video, id=video_id)

        # Collecting video details
        video_data = {
            'id': video.id,
            'title': video.video_file.name.split('/')[-1],
            'uploaded_at': video.uploaded_at,
            'FinalScore': video.final_score
        }

        # Collect Disfluency Summary
        disfluency_summary = DisfluencySummary.objects.filter(video_file=video).first()
        if disfluency_summary:
            video_data['DisfluencyReport'] = {
                'score': disfluency_summary.score,
                'most_frequent': disfluency_summary.most_frequent,
                'frequency': {
                    'Interjection': disfluency_summary.num_interjection,
                    'Block': disfluency_summary.num_block,
                    'Prolongation': disfluency_summary.num_prolongation,
                    'WordRepetition': disfluency_summary.num_word_repetition,
                    'SoundRepetition': disfluency_summary.num_sound_repetition
                },	
                'clip_wise_frequency':[]
            }



            # Collect Clip Disfluency
            clip_disfluencies = ClipDisfluency.objects.filter(video_file=video).values()
            for disf in clip_disfluencies:
                video_data['DisfluencyReport']['clip_wise_frequency'].append(
                    [
                        disf['clip_id'],
                        {
                            'Prolongation': disf['num_prolongation'],
                            'Interjection': disf['num_interjection'],
                            'Block': disf['num_block'],
                            'WordRepetition': disf['num_word_repetition'],
                            'SoundRepetition': disf['num_sound_repetition']
                        }	
                    ]
                )

        # Collect Facial Emotion Summary
        facial_emotion_summary = FacialEmotionSummary.objects.filter(video_file=video).first()
        if facial_emotion_summary:
            video_data['FacialEmotionReport'] = {
                'emotion_counts':{
                    'Anger': facial_emotion_summary.num_anger,
                    'Neutral': facial_emotion_summary.num_neutral,
                    'Surprise': facial_emotion_summary.num_surprise,
                    'Fear': facial_emotion_summary.num_fear,
                    'Happy': facial_emotion_summary.num_happy,
                    'Sad': facial_emotion_summary.num_sad,
                    'Contempt': facial_emotion_summary.num_contempt,
                    'Disgust': facial_emotion_summary.num_disgust
                }
            }


        # Collect Grammar Summary
        grammar_summary = GrammarSummary.objects.filter(video_file=video).first()
        if grammar_summary:
            video_data['GrammarReport'] = {
                'score': grammar_summary.score,
                'user_transcript': grammar_summary.input_transcript,
                'corrected_transcript': grammar_summary.corrected_transcript,
                'error_frequency': {
                    'Adjective': grammar_summary.num_adjective,
                    'Adjverb': grammar_summary.num_adjverb,
                    'Preposition': grammar_summary.num_preposition,
                    'Verb Form': grammar_summary.num_verbform,
                    'Verb Tense': grammar_summary.num_verbtense,
                    'Subject Verb Agreement': grammar_summary.num_subjectverbagreement,
                    'Determinant': grammar_summary.num_determiner,
                    'Noun': grammar_summary.num_noun,
                    'Pronoun': grammar_summary.num_pronoun,
                    'Conjunction': grammar_summary.num_conjunction,
                    'Miscellaneous': grammar_summary.num_miscellaneous,
                },
                'occurence_frequency': {
                    'Missing': grammar_summary.num_missing,
                    'Replaced': grammar_summary.num_replaced,
                    'Unnecessary': grammar_summary.num_unnecessary,
                }
                
            }


        # Collect Speech Emotion Summary
        speech_emotion_summary = SpeechEmotionSummary.objects.filter(video_file=video).first()
        if speech_emotion_summary:
            video_data['SpeechEmotionReport'] = {
                'NervousnessScore': speech_emotion_summary.nervousness_score,
                'StressLevel': speech_emotion_summary.stress_level,
                'emotion_counts':{
                    'Anger': speech_emotion_summary.num_anger,
                    'Calm': speech_emotion_summary.num_calm,
                    'Excited': speech_emotion_summary.num_excited,
                    'Fear': speech_emotion_summary.num_fear,
                    'Happy': speech_emotion_summary.num_happy,
                    'Sad': speech_emotion_summary.num_sad
                }
            }


        # Collect Hand Gesture Summary
        hand_gesture_summary = HandGestureSummary.objects.filter(video_file=video).first()
        # Collect Posture Summary
        posture_summary = PostureSummary.objects.filter(video_file=video).first()
        if posture_summary and hand_gesture_summary:
            video_data['PostureandHandReport'] = {
                'final_posture_score': posture_summary.score,
                'final_hand_score': hand_gesture_summary.score,
                'action_counts': {
                    'Hands Visible': hand_gesture_summary.num_visible,
                    'Hands Not Visible': hand_gesture_summary.num_notvisible,
                    'Hands Folded': hand_gesture_summary.num_folded,
                    'Looking Up': posture_summary.num_lookingup,
                    'Looking Down': posture_summary.num_lookingdown,
                    'Looking Left': posture_summary.num_lookingleft,
                    'Looking Right': posture_summary.num_lookingright,
                    'Looking Forward': posture_summary.num_lookingforward,
                    'Standing Straight': posture_summary.num_standingstraight,
                    'Not Standing Straight': posture_summary.num_notstandingstraight,
                }
            }

        # Return the video details as a JSON response
        return render(request, "result_per_video.html", {'result': video_data})
