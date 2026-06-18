from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Video)
admin.site.register(DisfluencySummary)
admin.site.register(ClipDisfluency)
admin.site.register(FacialEmotionSummary)
admin.site.register(GrammarSummary)
admin.site.register(PostureSummary)
admin.site.register(HandGestureSummary)
admin.site.register(SpeechEmotionSummary)