from django.apps import AppConfig

import whisper
from app.disfluency_analysis import DisfluencyAnalyser
from app.facial_emotion_analysis import FacialEmotionAnalyser
from app.grammar_analysis import GrammarAnalyser
from app.posture_hand_analysis import PoseAndHandProcessor
from app.speech_emotion_analysis import SpeechEmotionAnalyser
from concurrent.futures import ThreadPoolExecutor


class WebsiteConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'website'

    def load_model(model_class):
        return model_class()

    model_classes = [DisfluencyAnalyser, FacialEmotionAnalyser, GrammarAnalyser, PoseAndHandProcessor, SpeechEmotionAnalyser]

    with ThreadPoolExecutor() as executor:
        models = list(executor.map(load_model, model_classes))

    analysis_models = {cls.__name__: model for cls, model in zip(model_classes, models)}
    analysis_models['Whisper'] = whisper.load_model("base")