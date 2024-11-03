from website.models import *

def save_results(consolidated_result, video):
    disf1 = DisfluencySummary.objects.create(
        video_file = video, 
        score = consolidated_result['DisfluencyReport'].score,
        most_frequent = consolidated_result['DisfluencyReport'].most_frequent,
        num_interjection = consolidated_result['DisfluencyReport'].frequency.get('Interjection', 0),
        num_block = consolidated_result['DisfluencyReport'].frequency.get('Block', 0),
        num_prolongation = consolidated_result['DisfluencyReport'].frequency.get('Prolongation', 0),
        num_word_repetition = consolidated_result['DisfluencyReport'].frequency.get('WordRepetition', 0),
        num_sound_repetition = consolidated_result['DisfluencyReport'].frequency.get('SoundRepetition', 0)
    )

    disf2 = []
    for clip in consolidated_result['DisfluencyReport'].clip_wise_frequency:
        disf2.append(
            ClipDisfluency.objects.create(
                video_file = video,
                clip_id = clip[0],
                num_interjection = clip[1]['Interjection'],
                num_block = clip[1]['Block'],
                num_prolongation = clip[1]['Prolongation'],
                num_word_repetition = clip[1]['WordRepetition'],
                num_sound_repetition = clip[1]['SoundRepetition']
            )
        )
    
    face = FacialEmotionSummary.objects.create(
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

    gram = GrammarSummary.objects.create(
        video_file = video,
        score = consolidated_result['GrammarReport'].score,
        input_transcript = " ".join(consolidated_result['GrammarReport'].user_transcript),
        corrected_transcript = " ".join(consolidated_result['GrammarReport'].corrected_transcript),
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
        num_miscellaneous = consolidated_result['GrammarReport'].error_frequency['Miscellaneous'],
        num_missing = consolidated_result['GrammarReport'].occurence_frequency['Missing'],
        num_replaced = consolidated_result['GrammarReport'].occurence_frequency['Replaced'],
        num_unnecessary = consolidated_result['GrammarReport'].occurence_frequency['Unnecessary']
    )

    speech = SpeechEmotionSummary.objects.create(
        video_file = video,
        nervousness_score = consolidated_result['SpeechEmotionReport'].get_average_nervousness(),
        stress_level = consolidated_result['SpeechEmotionReport'].get_stress_levels(),
        num_anger = consolidated_result['SpeechEmotionReport'].emotion_counts['Anger'],
        num_calm = consolidated_result['SpeechEmotionReport'].emotion_counts['Calm'],
        num_excited = consolidated_result['SpeechEmotionReport'].emotion_counts['Excited'],
        num_fear = consolidated_result['SpeechEmotionReport'].emotion_counts['Fear'],
        num_happy = consolidated_result['SpeechEmotionReport'].emotion_counts['Happy'],
        num_sad = consolidated_result['SpeechEmotionReport'].emotion_counts['Sad']
    )

    hand = HandGestureSummary.objects.create(
        video_file = video,
        score = consolidated_result['PostureandHandReport'].final_hand_score,
        num_visible = consolidated_result['PostureandHandReport'].action_counts.get('Hands Visible', 0),
        num_notvisible = consolidated_result['PostureandHandReport'].action_counts.get('Hands Not Visible', 0),
        num_folded = consolidated_result['PostureandHandReport'].action_counts.get('Hands Folded', 0)
    )

    post = PostureSummary.objects.create(
        video_file = video,
        score = consolidated_result['PostureandHandReport'].final_posture_score,
        num_lookingup = consolidated_result['PostureandHandReport'].action_counts.get('Looking Up', 0),
        num_lookingdown = consolidated_result['PostureandHandReport'].action_counts.get('Looking Down', 0),
        num_lookingleft = consolidated_result['PostureandHandReport'].action_counts.get('Looking Left', 0),
        num_lookingright = consolidated_result['PostureandHandReport'].action_counts.get('Looking Right', 0),
        num_lookingforward = consolidated_result['PostureandHandReport'].action_counts.get('Looking Forward', 0),
        num_standingstraight = consolidated_result['PostureandHandReport'].action_counts.get('Standing Straight', 0),
        num_notstandingstraight = consolidated_result['PostureandHandReport'].action_counts.get('Not Standing Straight', 0)
    )

    text_emotion = TextEmotionSummary.objects.create(
        video_file=video,
        num_sadness=consolidated_result['EmotionReport'].emotion_counts.get("Sadness", 0),
        num_joy=consolidated_result['EmotionReport'].emotion_counts.get("Joy", 0),
        num_love=consolidated_result['EmotionReport'].emotion_counts.get("Love", 0),
        num_anger=consolidated_result['EmotionReport'].emotion_counts.get("Anger", 0),
        num_fear=consolidated_result['EmotionReport'].emotion_counts.get("Fear", 0),
        num_surprise=consolidated_result['EmotionReport'].emotion_counts.get("Surprise", 0)
    )

    video.final_score = consolidated_result["FinalScore"]
    video.save()

    # metrics = {
    #     "disf1": disf1,
    #     "disf2": disf2,
    #     "face": face,
    #     "gram": gram,
    #     "hand": hand,
    #     "post": post,
    #     'speech': speech
    # }

    # return metrics
