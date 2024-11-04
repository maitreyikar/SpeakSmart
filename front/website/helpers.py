# helpers.py

from .models import *
import json
from django.shortcuts import get_object_or_404

def get_models_with_scores(user):
    models_with_scores = {
        'Overall': [{'score': entry['final_score'], 'uploaded_at': entry['uploaded_at']} for entry in Video.objects.filter(user=user).values('final_score', 'uploaded_at')],
        'DisfluencySummary': [{'score': entry['score'], 'uploaded_at': entry['video_file__uploaded_at']} for entry in DisfluencySummary.objects.filter(video_file__user=user).values('score', 'video_file__uploaded_at')],
        'GrammarSummary': [{'score': entry['score'], 'uploaded_at': entry['video_file__uploaded_at']} for entry in GrammarSummary.objects.filter(video_file__user=user).values('score', 'video_file__uploaded_at')],
        'HandGestureSummary': [{'score': entry['score'], 'uploaded_at': entry['video_file__uploaded_at']} for entry in HandGestureSummary.objects.filter(video_file__user=user).values('score', 'video_file__uploaded_at')],
        'PostureSummary': [{'score': entry['score'], 'uploaded_at': entry['video_file__uploaded_at']} for entry in PostureSummary.objects.filter(video_file__user=user).values('score', 'video_file__uploaded_at')],
        'SpeechEmotionSummary': [{'score': entry['nervousness_score'], 'uploaded_at': entry['video_file__uploaded_at']} for entry in SpeechEmotionSummary.objects.filter(video_file__user=user).values('nervousness_score', 'video_file__uploaded_at')],
    }

    return json.dumps(models_with_scores, default=str)


def get_emotion_totals(user):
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
    
    text_emotions = TextEmotionSummary.objects.filter(video_file__user=user)
    text_emotions_totals = {
        'Sad': sum(te.num_sadness for te in text_emotions),
        'Joy': sum(te.num_joy for te in text_emotions),
        'Love': sum(te.num_love for te in text_emotions),
        'Anger': sum(te.num_anger for te in text_emotions),
        'Fear': sum(te.num_fear for te in text_emotions),
        'Surprise': sum(te.num_surprise for te in text_emotions),
    }

    return json.dumps({
        'FacialEmotionSummary': facial_emotion_totals,
        'SpeechEmotionSummary': speech_emotion_totals,
        'TextEmotionSummary': text_emotions_totals
    }, default=str)

def get_video_details(video_id):
    video = get_object_or_404(Video, id=video_id)
    video_data = {
        'id': video.id,
        'title': video.video_file.name.split('/')[-1],
        'uploaded_at': video.uploaded_at,
        'FinalScore': video.final_score
    }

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
            'clip_wise_frequency': []
        }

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

    facial_emotion_summary = FacialEmotionSummary.objects.filter(video_file=video).first()
    if facial_emotion_summary:
        video_data['FacialEmotionReport'] = {
            'emotion_counts': {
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

    speech_emotion_summary = SpeechEmotionSummary.objects.filter(video_file=video).first()
    if speech_emotion_summary:
        video_data['SpeechEmotionReport'] = {
            'NervousnessScore': speech_emotion_summary.nervousness_score,
            'StressLevel': speech_emotion_summary.stress_level,
            'emotion_counts': {
                'Anger': speech_emotion_summary.num_anger,
                'Calm': speech_emotion_summary.num_calm,
                'Excited': speech_emotion_summary.num_excited,
                'Fear': speech_emotion_summary.num_fear,
                'Happy': speech_emotion_summary.num_happy,
                'Sad': speech_emotion_summary.num_sad
            }
        }

    hand_gesture_summary = HandGestureSummary.objects.filter(video_file=video).first()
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

    text_emotion_summary = TextEmotionSummary.objects.filter(video_file=video).first()
    if text_emotion_summary:
        video_data['TextEmotionReport'] = {
            'emotion_counts': {
                'Sadness': text_emotion_summary.num_sadness,
                'Joy': text_emotion_summary.num_joy,
                'Love': text_emotion_summary.num_love,
                'Anger': text_emotion_summary.num_anger,
                'Fear': text_emotion_summary.num_fear,
                'Surprise': text_emotion_summary.num_surprise
            }
        }

    return video_data
