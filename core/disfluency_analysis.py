import torch.nn as nn
import torch.nn.functional as F
import torch
from transformers import Wav2Vec2Model, Wav2Vec2Processor
import wave
import os
import sys
import torchaudio
import librosa
import soundfile as sf
from joblib import Parallel, delayed
import collections, functools, operator
import math


class CNNBinaryClassifier(nn.Module):
    def __init__(self):
        super(CNNBinaryClassifier, self).__init__()
        
        # First Conv Layer: out_channels = 8, kernel_size = (3,3), followed by max-pool and batch normalization
        self.conv1 = nn.Conv2d(in_channels=1, out_channels=8, kernel_size=(3, 3))
        self.bn1 = nn.BatchNorm2d(8)
        self.pool1 = nn.MaxPool2d(kernel_size=2)
        
        # Second Conv Layer: out_channels = 16, kernel_size = (3,3), followed by max-pool and batch normalization
        self.conv2 = nn.Conv2d(in_channels=8, out_channels=16, kernel_size=(3, 3))
        self.bn2 = nn.BatchNorm2d(16)
        self.pool2 = nn.MaxPool2d(kernel_size=2)
        
        # Flatten layer
        self.flatten = nn.Flatten()
        
        # Fully Connected Layers
        self.fc1 = nn.Linear(106400, 500) 
        self.dropout1 = nn.Dropout(p=0.5)
        self.fc2 = nn.Linear(500, 250)
        self.dropout2 = nn.Dropout(p=0.5)
        self.fc3 = nn.Linear(250, 100)
        self.fc4 = nn.Linear(100, 10)
        self.fc5 = nn.Linear(10, 2)
        
        
    def forward(self, x):
        # Apply first convolutional block
        x = self.pool1(F.relu(self.bn1(self.conv1(x))))
        
        # Apply second convolutional block
        x = self.pool2(F.relu(self.bn2(self.conv2(x))))
        
        # Flatten the output for fully connected layers
        x = self.flatten(x)
        
        # Fully connected layers with ReLU activations
        x = F.relu(self.fc1(x))
        x = self.dropout1(x) 
        x = F.relu(self.fc2(x))
        x = self.dropout2(x) 
        x = F.relu(self.fc3(x))
        x = F.relu(self.fc4(x))
        
        x = self.fc5(x)        
        x = F.softmax(x, dim = 1)
        
        return x

class CNNBinaryClassifier2(nn.Module):
    def __init__(self):
        super(CNNBinaryClassifier2, self).__init__()
        
        # First Conv Layer: out_channels = 8, kernel_size = (3,3), followed by max-pool and batch normalization
        self.conv1 = nn.Conv2d(in_channels=1, out_channels=16, kernel_size=(3, 3))
        self.bn1 = nn.BatchNorm2d(16)
        self.pool1 = nn.MaxPool2d(kernel_size=2)
        
        # Second Conv Layer: out_channels = 16, kernel_size = (3,3), followed by max-pool and batch normalization
        self.conv2 = nn.Conv2d(in_channels=16, out_channels=32, kernel_size=(3, 3))
        self.bn2 = nn.BatchNorm2d(32)
        self.pool2 = nn.MaxPool2d(kernel_size=2)
        
        # Flatten layer
        self.flatten = nn.Flatten()
        
        # Fully Connected Layers
        self.fc1 = nn.Linear(212800, 500)  # Adjust based on output size from conv2 + pooling
        self.fc2 = nn.Linear(500, 250)
        self.fc3 = nn.Linear(250, 100)
        self.fc4 = nn.Linear(100, 10)
        self.fc5 = nn.Linear(10, 2)
        
    def forward(self, x):
        # Apply first convolutional block
        x = self.pool1(F.relu(self.bn1(self.conv1(x))))
        
        # Apply second convolutional block
        x = self.pool2(F.relu(self.bn2(self.conv2(x))))
        
        # Flatten the output for fully connected layers
        x = self.flatten(x)
        
        # Fully connected layers with ReLU activations and Dropout
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = F.relu(self.fc3(x))
        x = F.relu(self.fc4(x))
        
        # Output layer (logits for binary classification)
        x = self.fc5(x)
        
        return x

class DisfluencyReport():

    def __init__(self, clip_disfluencies):
        self.num_disfluencies = 0
        self.clip_wise_frequency = clip_disfluencies
        self.frequency = dict(functools.reduce(operator.add, map(collections.Counter, [d[1] for d in self.clip_wise_frequency])))
        self.most_frequent = ""
        
        max_freq = max(self.frequency.values())
        for key, value in self.frequency.items():
            if value == max_freq:
                self.most_frequent = key
                break
        
        self.num_disfluencies = sum(self.frequency.values())
        
        if self.num_disfluencies == 0:
            self.score = 10
        else:
            self.score = math.ceil(round((len(self.clip_wise_frequency) * 5 - self.num_disfluencies) / (len(self.clip_wise_frequency) * 5), 3) * 10)

        if self.score < 10:
            increment = (10 - self.score) * 0.5  
            new_value = self.score + increment
            self.score =  min(new_value, 10)
            
        
            
class DisfluencyAnalyser():
    def __init__(self, modelpath = "analysis_models/"):
        embedding_model_name = "facebook/wav2vec2-base-960h"
        embedding_model = Wav2Vec2Model.from_pretrained(embedding_model_name)
        embedding_processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-base-960h")

        prolongation_model = CNNBinaryClassifier()
        checkpoint = torch.load(modelpath + "prolongation_detector.pth", weights_only = True, map_location="cpu")
        prolongation_model.load_state_dict(checkpoint['model_state_dict'])

        interjection_model = CNNBinaryClassifier()
        checkpoint = torch.load(modelpath + "interjection_detector.pth", weights_only = True, map_location="cpu")
        interjection_model.load_state_dict(checkpoint['model_state_dict'])

        block_model = CNNBinaryClassifier()
        checkpoint = torch.load(modelpath + "block_detector.pth", weights_only = True, map_location="cpu")
        block_model.load_state_dict(checkpoint['model_state_dict'])

        wrep_model = CNNBinaryClassifier2()
        checkpoint = torch.load(modelpath + "wordrep_detector.pth", weights_only = True, map_location="cpu")
        wrep_model.load_state_dict(checkpoint['model_state_dict'])

        srep_model = CNNBinaryClassifier2()
        checkpoint = torch.load(modelpath + "soundrep_detector.pth", weights_only = True, map_location="cpu")
        srep_model.load_state_dict(checkpoint['model_state_dict'])

        self.models = {
            "wav2vecmodel": embedding_model,
            "wav2vecprocessor": embedding_processor,
            "Prolongation": prolongation_model,
            "Interjection": interjection_model,
            "Block": block_model,
            "WordRepetition": wrep_model,
            "SoundRepetition": srep_model
        }

    def split_file(self, file_path, clip_duration=3.0, target_sample_rate=16000):
        audio, _ = librosa.load(file_path, sr=target_sample_rate)
        clip_length = int(clip_duration * target_sample_rate)
        num_clips = len(audio) // clip_length
        return [audio[i*clip_length:(i+1)*clip_length] for i in range(num_clips)]

    def analyse_clip(self, i, clip):
        try:
            waveform = torch.tensor(clip).squeeze(0)
            input_values = self.models["wav2vecprocessor"](waveform, return_tensors="pt", padding=True, sampling_rate=16000).input_values
            with torch.no_grad():
                clip_embedding = self.models["wav2vecmodel"](input_values).last_hidden_state
                
            if clip_embedding.shape[1] != 149:
                raise ValueError
            
            res = {}
            for key in self.models.keys():
                if key != "wav2vecprocessor" and key != "wav2vecmodel":
                    outputs = self.models[key](torch.unsqueeze(clip_embedding, dim=0))
                    res[key] = torch.max(outputs, 1)[1].item()
            return (i, res)

        except Exception as e:
            return None
          
    def get_disfluency_report(self, audio_file_path):
        clips = self.split_file(audio_file_path)
        res = Parallel(n_jobs=len(clips), prefer="threads")(delayed(self.analyse_clip)(i, clip) for i, clip in enumerate(clips))
        return DisfluencyReport(res)

