import whisper
import nltk
#from moviepy.editor import VideoFileClip
import subprocess
import concurrent.futures
import os
import sys

sys.path.append(os.path.abspath('front/app/'))


from disfluency_analysis import DisfluencyAnalyser
from facial_emotion_analysis import FacialEmotionAnalyser
from grammar_analysis import GrammarAnalyser
from posture_hand_analysis import PoseAndHandProcessor
from speech_emotion_analysis import SpeechEmotionAnalyser

model_path = "../analysis_models/"
disf = DisfluencyAnalyser(model_path)
fer = FacialEmotionAnalyser(model_path)
gram = GrammarAnalyser(model_path)
poshand = PoseAndHandProcessor()
speechemo = SpeechEmotionAnalyser(model_path)


def get_audio(src_video, dest_audio):
    subprocess.run(
        ["ffmpeg", "-i", src_video, "-q:a", "0", "-map", "a", dest_audio],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

def get_transcript(audio_file_path):
    model = whisper.load_model("base")
    result = model.transcribe(audio_file_path, fp16=False)
    sent_text = nltk.sent_tokenize(result['text'])
    return sent_text


def analyse_video(video_file_name):
    video_path = "media/videos/" + video_file_name
    audio_path = "media/audios/" + video_file_name[:-4] + ".mp3"

    get_audio(video_path, audio_path)
    user_transcript = get_transcript(audio_path)
    consolidated_result = {}

    with concurrent.futures.ProcessPoolExecutor() as executor:
        futures = [
            executor.submit(disf.get_disfluency_report(audio_path)),
            executor.submit(fer.get_facial_emotion_report(video_path)),
            executor.submit(gram.get_grammar_report(user_transcript)),
            executor.submit(poshand.get_posture_hand_report(video_path)),
            executor.submit(speechemo.get_speech_emotion_report(audio_path)),
        ]

        for future in concurrent.futures.as_completed(futures):
            try:
                result = future.result()  
                consolidated_result[type(result).__name__] = result
            except Exception as exc:
                print("Generated an exception:", exc)

    return consolidated_result


res = analyse_video("plswork.mp4")

print(res['DisfluencyReport'].__dict__)
print(res['GrammarReport'].__dict__)
print(res['SpeechEmotionReport'].__dict__)



