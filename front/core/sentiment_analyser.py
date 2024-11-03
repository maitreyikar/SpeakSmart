import torch
from transformers import RobertaTokenizer, RobertaForSequenceClassification
from collections import defaultdict

class TextEmotionReport:
    def __init__(self):
        # Dictionary to hold emotion names (capitalized) and their frequencies
        self.emotion_counts = defaultdict(int)
        self.emotion_percentages = {}

    def update_counts(self, predicted_emotions):
        for emotion, confidence in predicted_emotions.items():
            # Capitalize emotion name for consistency
            emotion_name = emotion.capitalize()
            self.emotion_counts[emotion_name] += confidence

    def calculate_percentages(self):
        total = sum(self.emotion_counts.values())
        for emotion, count in self.emotion_counts.items():
            self.emotion_percentages[emotion] = (count / total) * 100 if total > 0 else 0

class TextEmotionAnalyser:
    def __init__(self, model_path="nikhi/capstone/text_sentiment"):
        self.tokenizer = RobertaTokenizer.from_pretrained(model_path)
        self.model = RobertaForSequenceClassification.from_pretrained(model_path)
        self.model.eval()
        self.device = torch.device('cpu')  # Change to 'cuda' if using a GPU

    def analyze_transcript(self, sentences):
        # Create an instance of TextEmotionReport
        report = TextEmotionReport()

        # Process each sentence and update the report
        for sentence in sentences:
            predicted_emotions = self.get_emotion_report(sentence)
            report.update_counts(predicted_emotions)

        # Calculate emotion percentages once all sentences are processed
        report.calculate_percentages()
        return report

    def get_emotion_report(self, sentence):
        # Tokenize and prepare inputs
        inputs = self.tokenizer(sentence, return_tensors='pt', truncation=True, padding=True, max_length=128)
        inputs = {key: value.to(self.device) for key, value in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
            probabilities = torch.softmax(logits, dim=1)[0]

            # Get top 3 emotions and their respective probabilities
            top_probs, top_labels = torch.topk(probabilities, 3)
            predicted_emotions = {f"Emotion_{i+1}": prob.item() * 100 for i, prob in enumerate(top_probs)}

        return predicted_emotions

