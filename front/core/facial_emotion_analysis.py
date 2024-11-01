from ultralytics import YOLO
from collections import defaultdict, Counter
import cv2

class FacialEmotionReport:
    def __init__(self):
        self.emotion_counts = {}
        # self.top_emotion_crops = defaultdict(list)
        
    def update_statistics(self, emotions, cropped_face):
        for emotion in emotions:
            if emotion not in self.emotion_counts:
                self.emotion_counts[emotion] = 0
            self.emotion_counts[emotion] += 1
            
        # top_3_emotions = [emotion for emotion, _ in self.emotion_counts.most_common(3)]
        # for emotion in top_3_emotions:
        #     if emotion in emotions:
        #         if len(self.top_emotion_crops[emotion]) < 3:
        #             self.top_emotion_crops[emotion].append(cropped_face.copy())
                    
    def get_statistics(self):
        return dict(self.emotion_counts)
    
    def get_top_emotion_crops(self):
        return dict(self.top_emotion_crops)

class FacialEmotionAnalyser:
    def __init__(self, modelpath = "analysis_models/"):
        self.face_model = YOLO(modelpath + "face_detector.pt")  # Face detection
        self.emotion_model = YOLO(modelpath + "face_emotion_classifier.pt")  # Emotion detection

    def detect_faces(self, frame):
        face_results = self.face_model.predict(source=frame, verbose=False)
        faces = []
        
        for face in face_results[0].boxes:
            x_center, y_center, width, height = face.xywhn[0].cpu().numpy()
            x_min = int((x_center - width / 2) * frame.shape[1])
            y_min = int((y_center - height / 2) * frame.shape[0])
            x_max = int((x_center + width / 2) * frame.shape[1])
            y_max = int((y_center + height / 2) * frame.shape[0])
            faces.append((x_min, y_min, x_max, y_max))
        
        return faces

    def detect_emotions(self, cropped_face):
        emotion_results = self.emotion_model.predict(source=cropped_face, verbose=False)
        emotions = []
        
        for emotion in emotion_results[0].boxes:
            detected_class = int(emotion.cls.cpu().numpy())
            emotion_label = self.emotion_model.names[detected_class]
            emotions.append(emotion_label)
        
        return emotions

    def get_facial_emotion_report(self, video_path):
        video = cv2.VideoCapture(video_path)
        fps = int(video.get(cv2.CAP_PROP_FPS))
        frame_count = 0

        report = FacialEmotionReport()
        while True:
            ret, frame = video.read()
            if not ret:
                break

            if frame_count % fps == 0:
                faces = self.detect_faces(frame)

                for (x_min, y_min, x_max, y_max) in faces:
                    cropped_face = frame[y_min:y_max, x_min:x_max]
                    emotions = self.detect_emotions(cropped_face)
                    
                    # Update statistics with emotions and cropped face
                    report.update_statistics(emotions, cropped_face)
                        
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            frame_count += 1

        video.release()
        return report

# Paths to models and video
# face_model_path = '/Users/malayshikhar/Desktop/Facial_Emotion/Face_detection/Model2/weights/best.pt'
# emotion_model_path = '/Users/malayshikhar/Desktop/Facial_Emotion/emotion_detection/Model2/weights/best.pt'
# video_path = '/Users/malayshikhar/Desktop/Facial_Emotion/sample2.mp4'

# facial_emotion = FacialEmotionAnalyser(face_model_path, emotion_model_path)
# report = facial_emotion.process_video(video_path)

