from website.models import *


def save_results(consolidated_result, video):
    DisfluencySummary.objects.create(
        video_file = video, 
        score = consolidated_result['DisfluencyReport'].score,
        most_frequent = consolidated_result['DisfluencyReport'].most_frequent,
        num_interjection = consolidated_result['DisfluencyReport'].frequency['interjection'],
        num_block = consolidated_result['DisfluencyReport'].frequency['block'],
        num_prolongation = consolidated_result['DisfluencyReport'].frequency['prolongation'],
        num_word_repetition = consolidated_result['DisfluencyReport'].frequency['wordrep'],
        num_sound_repetition = consolidated_result['DisfluencyReport'].frequency['soundrep']
    )

    for clip in consolidated_result['DisfluencyReport'].clip_wise_frequency:
        ClipDisfluency.objects.create(
            video_file = video,
            clip_id = clip[0][0],
            num_interjection = clip[1]['interjection'],
            num_block = clip[1]['block'],
            num_prolongation = clip[1]['prolongation'],
            num_word_repetition = clip[1]['wordrep'],
            num_sound_repetition = clip[1]['soundrep']
        )
    
    FacialEmotionSummary.objects.create(
        video_file = video,
        num_anger = consolidated_result['FacialEmotionReport'].emotion_counts.get("Anger", 0),
        num_neutral = consolidated_result['FacialEmotionReport'].emotion_counts.get("Neutral", 0),
        num_surprise = consolidated_result['FacialEmotionReport'].emotion_counts.get("Surprise", 0),
        num_fear = consolidated_result['FacialEmotionReport'].emotion_counts.get("Fear", 0),
        num_happy = consolidated_result['FacialEmotionReport'].emotion_counts.get("Happy", 0),
        num_sad = consolidated_result['FacialEmotionReport'].emotion_counts.get("Sad", 0),
        num_contempt = consolidated_result['FacialEmotionReport'].emotion_counts.get("Contempt", 0),
        num_disgust = consolidated_result['FacialEmotionReport'].emotion_counts.get("Disgust", 0)
    )

    GrammarSummary.objects.create(
        video_file = video,
        score = consolidated_result['GrammarReport'].score,
        input_transcript = consolidated_result['GrammarReport'].user_transcript,
        corrected_transcript = consolidated_result['GrammarReport'].corrected_transcript,
        num_adjective = consolidated_result['GrammarReport'].error_frequency['Adjective'],
        num_adjverb = consolidated_result['GrammarReport'].error_frequency['Adverb'],
        num_preposition = consolidated_result['GrammarReport'].error_frequency['Preposition'],
        num_verbform = consolidated_result['GrammarReport'].error_frequency['Verb Form'],
        num_verbtense = consolidated_result['GrammarReport'].error_frequency['Verb Tense'],
        num_subjectverbagreement = consolidated_result['GrammarReport'].error_frequency['Subject Verb Agreement'],
        num_determiner = consolidated_result['GrammarReport'].error_frequency['Determinant'],
        num_noun = consolidated_result['GrammarReport'].error_frequency['Noun'],
        num_pronoun = consolidated_result['GrammarReport'].error_frequency['Pronoun'],
        num_conjunction = consolidated_result['GrammarReport'].error_frequency['Conjunction'],
        num_missing = consolidated_result['GrammarReport'].occurence_frequency['Missing'],
        num_replaced = consolidated_result['GrammarReport'].occurence_frequency['Replaced'],
        num_unnecessary = consolidated_result['GrammarReport'].occurence_frequency['Unnecessary']
    )

    SpeechEmotionSummary.objects.create(
        video_file = video,
        nervousness_score = consolidated_result['SpeechEmotionReport'].get_average_nervousness(),
        stress_level = consolidated_result['SpeechEmotionReport'].get_stress_levels(),
        num_anger = consolidated_result['SpeechEmotionReport'].emotion_counts['anger'],
        num_calm = consolidated_result['SpeechEmotionReport'].emotion_counts['calm'],
        num_excited = consolidated_result['SpeechEmotionReport'].emotion_counts['excited'],
        num_fear = consolidated_result['SpeechEmotionReport'].emotion_counts['fear'],
        num_happy = consolidated_result['SpeechEmotionReport'].emotion_counts['happy'],
        num_sad = consolidated_result['SpeechEmotionReport'].emotion_counts['sad']
    )