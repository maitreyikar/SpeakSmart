import torch
import librosa
import numpy as np
from torch.nn import functional as F
from collections import Counter, defaultdict

# BiLSTM Model for speech emotion recognition
class BiLSTMModel(torch.nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim, num_layers):
        super(BiLSTMModel, self).__init__()
        self.lstm = torch.nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True, bidirectional=True)
        self.fc = torch.nn.Linear(hidden_dim * 2, output_dim)

    def forward(self, x, lengths):
        packed_input = torch.nn.utils.rnn.pack_padded_sequence(x, lengths, batch_first=True, enforce_sorted=False)
        packed_output, (h_n, c_n) = self.lstm(packed_input)
        h_n = torch.cat((h_n[-2, :, :], h_n[-1, :, :]), dim=1)
        out = self.fc(h_n)
        return out

# Class to handle analysis results
class SpeechEmotionReport:
    def __init__(self):
        self.emotions = ['Anger', 'Calm', 'Excited', 'Fear', 'Happy', 'Sad']
        self.emotion_counts = {emotion: 0 for emotion in self.emotions}  # Initialize all emotions with 0
        self.nervousness_scores = []
        self.stress_levels = []

    def update_statistics(self, predicted_emotion, nervousness_score, stress_level):
        self.emotion_counts[predicted_emotion] += 1
        self.nervousness_scores.append(nervousness_score)
        self.stress_levels.append(stress_level)

    def get_average_nervousness(self):
        return round(np.mean(self.nervousness_scores), 2)

    def get_statistics(self):
        return self.emotion_counts

    def get_stress_levels(self):
        if 'high' in self.stress_levels:
            return 'high'
        elif 'medium' in self.stress_levels:
            return 'medium'
        else:
            return 'low'

# Class to handle audio processing and emotion detection
class SpeechEmotionAnalyser:
    def __init__(self, modelpath = "analysis_models/"):
        input_dim = 13 + 12 + 128 + 7 + 6  # Example feature dimensions
        hidden_dim = 128
        output_dim = 6  # Example: 6 emotions
        num_layers = 2

        self.model = BiLSTMModel(input_dim, hidden_dim, output_dim, num_layers)
        self.model.load_state_dict(torch.load(modelpath + 'speech_emotion_detector.pth', map_location="cpu", weights_only=True))
        self.model.eval()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = self.model.to(self.device)

    def extract_features(self, audio_segment, sr=22050):
        y = audio_segment
        n_fft = min(1024, len(y))

        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, n_fft=n_fft)
        chroma = librosa.feature.chroma_stft(y=y, sr=sr, n_fft=n_fft)
        mel = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=n_fft)
        contrast = librosa.feature.spectral_contrast(y=y, sr=sr, n_fft=n_fft)
        tonnetz = librosa.feature.tonnetz(y=librosa.effects.harmonic(y), sr=sr)

        pitch = librosa.yin(y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'))
        jitter = np.std(pitch) / np.mean(pitch) if len(pitch) > 0 and np.mean(pitch) != 0 else 0
        shimmer = np.mean(np.abs(librosa.effects.harmonic(y) - y))
        intensity = librosa.feature.rms(y=y)

        stress_level = self._calculate_stress_level(np.mean(pitch) if len(pitch) > 0 else 0, jitter, shimmer, np.mean(intensity))
        nervousness_score = (jitter + shimmer) * 50

        features = np.concatenate((mfccs, chroma, mel, contrast, tonnetz), axis=0)
        return features.T, nervousness_score, stress_level

    def _calculate_stress_level(self, pitch, jitter, shimmer, intensity):
        if pitch > 450 and jitter > 0.5 or shimmer > 0.5 and intensity > 0.6:
            return 'high'
        elif pitch > 350 and jitter > 0.2 or shimmer > 0.2 and intensity > 0.1:
            return 'medium'
        else:
            return 'low'

    def analyze_audio_segment(self, audio_segment, sr):
        features, nervousness_score, stress_level = self.extract_features(audio_segment, sr)
        if len(features) == 0:
            return None, 0, 'low'
            
        features = torch.tensor(features, dtype=torch.float32).unsqueeze(0).to(self.device)
        lengths = [features.shape[1]]

        with torch.no_grad():
            outputs = self.model(features, lengths)
            probabilities = F.softmax(outputs, dim=1)
            predicted = torch.argmax(probabilities, dim=1)

        emotions = ['Anger', 'Calm', 'Excited', 'Fear', 'Happy', 'Sad']
        predicted_emotion = emotions[predicted.item()]
        return predicted_emotion, nervousness_score, stress_level

    def get_speech_emotion_report(self, audio_path, segment_duration=3):
        # Load the audio file
        y, sr = librosa.load(audio_path, sr=22050)
        
        # Calculate number of samples per segment
        samples_per_segment = int(sr * segment_duration)
        
        # Initialize the report
        report = SpeechEmotionReport()
        
        # Process each segment
        for start in range(0, len(y), samples_per_segment):
            end = min(start + samples_per_segment, len(y))
            segment = y[start:end]
            
            # Only process segments that are long enough
            if len(segment) >= sr:  # At least 1 second of audio
                predicted_emotion, nervousness_score, stress_level = self.analyze_audio_segment(segment, sr)
                if predicted_emotion is not None:
                    report.update_statistics(predicted_emotion, nervousness_score, stress_level)
        
        return report

# # Path configurations
# model_path = 'ser_bilstm_model4.pth'
# audio_path = ''

# # Initialize and process the audio file
# analyser = AudioEmotionAnalyser(model_path)
# report = analyser.process_audio_file(audio_path)

# # Output statistics
# print("Emotion counts:", report.get_statistics())
# print("Average Nervousness Score:", report.get_average_nervousness())
# print("Stress level:", report.get_stress_levels())