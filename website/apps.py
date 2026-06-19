from django.apps import AppConfig

import whisper
from core.disfluency_analysis import DisfluencyAnalyser
from core.facial_emotion_analysis import FacialEmotionAnalyser
from core.grammar_analysis import GrammarAnalyser
from core.posture_hand_analysis import PoseAndHandProcessor
from core.speech_emotion_analysis import SpeechEmotionAnalyser
from core.text_emotion_analysis import TextEmotionAnalyser
from concurrent.futures import ThreadPoolExecutor

import os
import time

class WebsiteConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'website'
    analysis_models = None  # Will be populated in ready()

    def ready(self):
        if WebsiteConfig.analysis_models is not None:
            return  # Already loaded, prevent duplicate loading
        
        def load_model(model_class):
            return model_class()

        model_classes = [DisfluencyAnalyser, FacialEmotionAnalyser, GrammarAnalyser, PoseAndHandProcessor, SpeechEmotionAnalyser, TextEmotionAnalyser]

        start = time.time()
        with ThreadPoolExecutor() as executor:
            models = list(executor.map(load_model, model_classes))

        WebsiteConfig.analysis_models = {cls.__name__: model for cls, model in zip(model_classes, models)}
        WebsiteConfig.analysis_models['Whisper'] = whisper.load_model("base")

        if not os.path.exists("media/audios"): 
            os.makedirs("media/audios") 
        if not os.path.exists("media/videos"): 
            os.makedirs("media/videos") 
        
        end = time.time()
        print("Time taken for initial set up:", end - start)
        print()
