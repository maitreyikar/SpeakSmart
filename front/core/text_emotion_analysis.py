import torch 
from transformers import RobertaTokenizer, RobertaForSequenceClassification


class TextEmotionReport:
    def __init__(self):
        self.emotion_counts = dict(zip(TextEmotionAnalyser.label_map.values(), [0]*6))

    def update_counts(self, emotion):
        self.emotion_counts[emotion] += 1


class TextEmotionAnalyser:
    label_map = {0: "Sadness", 1: "Joy", 2: "Love", 3:"Anger", 4: "Fear", 5: "Surprise"}
    
    def __init__(self, modelpath = "analysis_models/"):
        self.tokenizer = RobertaTokenizer.from_pretrained('roberta-base')
        self.model = RobertaForSequenceClassification.from_pretrained(modelpath + "text_emotion_detector")
        self.model.eval()
        self.device = torch.device('cpu')  # Change to 'cuda' if using a GPU

    def predict_emotion(self, sentence, device = "cpu"):
        inputs = self.tokenizer(sentence, return_tensors='pt', truncation=True, padding=True, max_length=128)
        inputs = {key: value.to(device) for key, value in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model(**inputs)
        logits = outputs.logits
        predicted_label_ind = torch.argmax(logits, dim=1).item()
        
        return TextEmotionAnalyser.label_map[predicted_label_ind]

    def get_text_emotion_report(self, transcript):
        report = TextEmotionReport()

        for sentence in transcript:
            emotion = self.predict_emotion(sentence.strip())
            report.update_counts(emotion)

        return report


