import whisper
import nltk
from moviepy.editor import VideoFileClip


def get_audio(src_video, dest_audio):
    video_clip = VideoFileClip(src_video)
    audio_clip = video_clip.audio
    audio_clip.write_audiofile(dest_audio)
    audio_clip.close()
    video_clip.close()

def get_transcript(audio_file_path):
    model = whisper.load_model("base")
    result = model.transcribe(audio_file_path)
    sent_text = nltk.sent_tokenize(result['text'])
    return sent_text

