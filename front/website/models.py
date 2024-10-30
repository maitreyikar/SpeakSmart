from django.db import models

# Create your models here.
# models.py
from django.db import models
from django.contrib.auth.models import User

class Video(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    video_file = models.FileField(upload_to='videos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.uploaded_at}"


class DisfluencySummary(models.Model):
    video_file = models.ForeignKey(Video, on_delete=models.CASCADE)
    score = models.FloatField(default=0)
    most_frequent = models.CharField(max_length=30)
    num_interjection = models.IntegerField(default=0)
    num_block = models.IntegerField(default=0)
    num_prolongation = models.IntegerField(default=0)
    num_word_repetition = models.IntegerField(default=0)
    num_sound_repetition = models.IntegerField(default=0)

    def __str__(self):
        return f"Username: {self.video_file.user.username}\nScore: {self.score}\nInterjections: {self.num_interjection}\nBlocks: {self.num_block}\nProlongations: {self.num_prolongation}\nWord repetitions: {self.num_word_repetition}\nSound repetitions: {self.num_sound_repetition}\n"

class ClipDisfluency(models.Model):
    video_file = models.ForeignKey(Video, on_delete=models.CASCADE)
    clip_id = models.IntegerField()
    num_interjection = models.IntegerField(default=0)
    num_block = models.IntegerField(default=0)
    num_prolongation = models.IntegerField(default=0)
    num_word_repetition = models.IntegerField(default=0)
    num_sound_repetition = models.IntegerField(default=0)

    def __str__(self):
        return f"Username: {self.video_file.user.username}\nClip: {self.clip_id}\nScore: {self.score}\nInterjections: {self.num_interjection}\nBlocks: {self.num_block}\nProlongations: {self.num_prolongation}\nWord repetitions: {self.num_word_repetition}\nSound repetitions: {self.num_sound_repetition}\n"


class FacialEmotionSummary(models.Model):
    video_file = models.ForeignKey(Video, on_delete=models.CASCADE)
    num_anger = models.IntegerField(default=0)
    num_neutral = models.IntegerField(default=0)
    num_surprise = models.IntegerField(default=0)
    num_fear = models.IntegerField(default=0)
    num_happy = models.IntegerField(default=0)
    num_sad = models.IntegerField(default=0)
    num_contempt = models.IntegerField(default=0)
    num_disgust = models.IntegerField(default=0)

class GrammarSummary(models.Model):
    video_file = models.ForeignKey(Video, on_delete=models.CASCADE)
    score = models.FloatField(default=0)
    input_transcript = models.CharField(max_length = 500)
    corrected_transcript = models.CharField(max_length = 500)
    num_adjective = models.IntegerField(default=0)
    num_adjverb = models.IntegerField(default=0)
    num_preposition = models.IntegerField(default=0)
    num_verbform = models.IntegerField(default=0)
    num_verbtense = models.IntegerField(default=0)
    num_subjectverbagreement = models.IntegerField(default=0)
    num_determiner = models.IntegerField(default=0)
    num_noun = models.IntegerField(default=0)
    num_pronoun = models.IntegerField(default=0)
    num_conjunction = models.IntegerField(default=0)
    num_missing = models.IntegerField(default=0)
    num_replaced = models.IntegerField(default=0)
    num_unnecessary = models.IntegerField(default=0)

class SpeechEmotionSummary(models.Model):
    video_file = models.ForeignKey(Video, on_delete=models.CASCADE)
    nervousness_score = models.FloatField(default=0)
    stress_level = models.CharField(max_length = 30)
    num_anger = models.IntegerField(default=0)
    num_calm = models.IntegerField(default=0)
    num_excited = models.IntegerField(default=0)
    num_fear = models.IntegerField(default=0)
    num_happy = models.IntegerField(default=0)
    num_sad = models.IntegerField(default=0)

class HandGestureSummary(models.Model):
    video_file = models.ForeignKey(Video, on_delete=models.CASCADE)
    score = models.FloatField(default=0)
    num_visible = models.IntegerField(default=0)
    num_notvisible = models.IntegerField(default=0)
    num_folded = models.IntegerField(default=0)

class PostureSummary(models.Model):
    video_file = models.ForeignKey(Video, on_delete=models.CASCADE)
    score = models.FloatField(default=0)
    num_lookingup = models.IntegerField(default=0)
    num_lookingdown = models.IntegerField(default=0)
    num_lookingleft = models.IntegerField(default=0)
    num_lookingright = models.IntegerField(default=0)
    num_lookingforward = models.IntegerField(default=0)
    num_standingstraight = models.IntegerField(default=0)
    num_notstandingstraight = models.IntegerField(default=0)
