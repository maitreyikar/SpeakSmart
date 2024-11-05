import nltk
import subprocess
import concurrent.futures
import pickle
from moviepy.editor import VideoFileClip
from django.core.exceptions import ValidationError


def validate_video_duration(video_file):
    with VideoFileClip(video_file) as video:
        duration = video.duration 
        if duration > 60:
            raise ValidationError("Video length should not exceed 60 seconds.")
        elif duration < 8:
            raise ValidationError("Video length should not be less than 8 seconds.")
    

def get_audio(src_video, dest_audio):
    subprocess.run(
        ["ffmpeg", '-y', "-i", src_video, "-q:a", "0", "-map", "a", dest_audio],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

def get_transcript(audio_file_path, whisper_model):
    result = whisper_model.transcribe(audio_file_path, fp16=False)
    sent_text = nltk.sent_tokenize(result['text'])
    return sent_text

def compute_final_score(consolidated_result):
    return round(
        (consolidated_result['DisfluencyReport'].score + 
        consolidated_result['GrammarReport'].score + 
        consolidated_result['SpeechEmotionReport'].get_average_nervousness() / 10 + 
        consolidated_result['PostureandHandReport'].final_hand_score + 
        consolidated_result['PostureandHandReport'].final_posture_score) / 5
    , 2)
    

def analyse_video(video_file_name, analysis_models):
    video_path = "media/videos/" + video_file_name
    audio_path = "media/audios/" + video_file_name[:-4] + ".mp3"

    try:
        validate_video_duration(video_path)
        get_audio(video_path, audio_path)
        user_transcript = get_transcript(audio_path, analysis_models['Whisper'])
        consolidated_result = {}

        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(analysis_models['DisfluencyAnalyser'].get_disfluency_report, audio_path),
                executor.submit(analysis_models['FacialEmotionAnalyser'].get_facial_emotion_report, video_path),
                executor.submit(analysis_models['GrammarAnalyser'].get_grammar_report, user_transcript),
                executor.submit(analysis_models['PoseAndHandProcessor'].get_posture_hand_report, video_path),
                executor.submit(analysis_models['SpeechEmotionAnalyser'].get_speech_emotion_report, audio_path),
                executor.submit(analysis_models['TextEmotionAnalyser'].get_text_emotion_report, user_transcript),
            ]

            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()  
                    report_type = type(result).__name__
                    print("Generated", report_type)
                    consolidated_result[report_type] = result
                except Exception as exc:
                    print("Generated an exception while computing report:", exc)

        final_score = compute_final_score(consolidated_result)
        consolidated_result['FinalScore'] = final_score
        print("FINAL SCORE: ", final_score)

        with open('consolidated_result.pkl', 'wb') as file:
            pickle.dump(consolidated_result, file)
        
        return consolidated_result
    
    except ValidationError:
        print("Generated an exception while analysing video:", exc)
        return {'error': str(exc)[2:-2]}
    except Exception as exc:
        print("Generated an exception while analysing video:", exc)
        return {'error': str(exc)}





