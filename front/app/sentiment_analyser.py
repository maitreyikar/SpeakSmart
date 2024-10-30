import torch
from transformers import RobertaTokenizer, RobertaForSequenceClassification

class SentimentAnalyser:
    def __init__(self, model_path="path/to/your/roberta_model"):
        # Load the pre-trained tokenizer and model from the given path
        self.tokenizer = RobertaTokenizer.from_pretrained(model_path)
        self.model = RobertaForSequenceClassification.from_pretrained(model_path)
        self.model.eval()  # Set model to evaluation mode
        self.device = torch.device('cpu')  # Set to 'cuda' if you have a GPU

    def predict(self, sentence):
        # Tokenize and prepare input for the model
        inputs = self.tokenizer(sentence, return_tensors='pt', truncation=True, padding=True, max_length=128)
        inputs = {key: value.to(self.device) for key, value in inputs.items()}

        # Get model predictions
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
            predicted_label = torch.argmax(logits, dim=1).item()

        return predicted_label
