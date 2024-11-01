import nltk
import subprocess
import concurrent.futures
from openai import OpenAI
import os


def get_audio(src_video, dest_audio):
    subprocess.run(
        ["ffmpeg", '-y', "-i", src_video, "-q:a", "0", "-map", "a", dest_audio],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

def get_transcript(audio_file_path, whisper_model):
    result = whisper_model.transcribe(audio_file_path, fp16=False)
    print(result['text'])
    sent_text = nltk.sent_tokenize(result['text'])
    print(sent_text)
    return sent_text


def analyse_video(video_file_name, analysis_models):
    video_path = "media/videos/" + video_file_name
    audio_path = "media/audios/" + video_file_name[:-4] + ".mp3"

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
        ]

        for future in concurrent.futures.as_completed(futures):
            try:
                result = future.result()  
                report_type = type(result).__name__
                print("Generated", report_type)
                consolidated_result[report_type] = result
            except Exception as exc:
                print("Generated an exception:", exc)

    return consolidated_result




# res = analyse_video("plswork.mp4", None)

# print(res['DisfluencyReport'].__dict__)
# print(res['GrammarReport'].__dict__)
# print(res['SpeechEmotionReport'].__dict__)



