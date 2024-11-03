import numpy as np
import cv2
import mediapipe as mp
from collections import defaultdict

class PostureandHandReport:
    def __init__(self):
        self.action_counts = {}
        #self.sample_frames = {}
        self.pos_posture_raw_score = 0
        self.neg_posture_raw_score = 0
        self.pos_hand_raw_score = 0
        self.neg_hand_raw_score = 0
        self.final_posture_score = 0
        self.final_hand_score = 0

    def update_count(self, action, frame):
        if action not in self.action_counts:
            self.action_counts[action] = 0
        self.action_counts[action] += 1
        # if action not in self.sample_frames:
        #     self.sample_frames[action] = frame.copy()

    def calculate_score(self,):
        # Define scoring weights for each action
        positive_posture_actions = {
            "Looking Forward": 5,
            "Standing Straight": 4
        }
        negative_posture_actions = {
            "Looking Left": 1,
            "Looking Right": 1,
            "Looking Up": 1,
            "Looking Down": 1,
            "Not Standing Straight": 1
        }
        positive_hand_actions = {
            "Hands Folded": 3,
            "Hands Visible": 3        }
        negative_hand_actions = {
            "Hands Not Visible": 1
        }
        # Calculate raw score
        for action, count in self.action_counts.items():
            if action in positive_posture_actions:
                self.pos_posture_raw_score += positive_posture_actions[action] * count
            elif action in negative_posture_actions:
                self.neg_posture_raw_score += negative_posture_actions[action] * count
            if action in positive_hand_actions:
                self.pos_hand_raw_score += positive_hand_actions[action] * count
            elif action in negative_hand_actions:
                self.neg_hand_raw_score += negative_hand_actions[action] * count

        max_possible_posture_score = self.pos_posture_raw_score + self.neg_posture_raw_score
        self.final_posture_score = 10 - round((self.neg_posture_raw_score / max_possible_posture_score)  * 10, 2)

        max_possible_hand_score = self.pos_hand_raw_score + self.neg_hand_raw_score
        self.final_hand_score = 10 - round((self.neg_hand_raw_score / max_possible_hand_score)  * 10, 2)


class PoseAndHandProcessor:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_pose = mp.solutions.pose
        self.face_mesh = self.mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)
        self.pose = self.mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    def get_posture_hand_report(self, video_path):
        cap = cv2.VideoCapture(video_path)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        report = PostureandHandReport()
        frame_count = 0

        while cap.isOpened():
            success, image = cap.read()
            if not success:
                break

            if frame_count % fps == 0:
                # Flip and convert the image to RGB for processing
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                image.flags.writeable = False
                face_results = self.face_mesh.process(image)
                pose_results = self.pose.process(image)

                image.flags.writeable = True
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
                img_h, img_w, _ = image.shape

                # Process face landmarks for head pose estimation
                if face_results.multi_face_landmarks:
                    for face_landmarks in face_results.multi_face_landmarks:
                        face_2d, face_3d = [], []
                        for idx, lm in enumerate(face_landmarks.landmark):
                            if idx in [1, 33, 61, 199, 263, 291]:  # Select key landmarks
                                x, y = int(lm.x * img_w), int(lm.y * img_h)
                                face_2d.append([x, y])
                                face_3d.append([x, y, lm.z])

                        face_2d = np.array(face_2d, dtype=np.float64)
                        face_3d = np.array(face_3d, dtype=np.float64)

                        focal_length = 1 * img_w
                        cam_matrix = np.array([[focal_length, 0, img_h / 2],
                                               [0, focal_length, img_w / 2],
                                               [0, 0, 1]])
                        distortion_matrix = np.zeros((4, 1), dtype=np.float64)

                        success, rotation_vec, translation_vec = cv2.solvePnP(face_3d, face_2d, cam_matrix, distortion_matrix)
                        rmat, _ = cv2.Rodrigues(rotation_vec)
                        angles, _, _, _, _, _ = cv2.RQDecomp3x3(rmat)

                        x_angle = angles[0] * 360
                        y_angle = angles[1] * 360
                        z_angle = angles[2] * 360

                        # Determine head pose direction
                        if y_angle < -10:
                            head_pose_text = "Looking Left"
                        elif y_angle > 10:
                            head_pose_text = "Looking Right"
                        elif x_angle < -10:
                            head_pose_text = "Looking Down"
                        elif x_angle > 10:
                            head_pose_text = "Looking Up"
                        else:
                            head_pose_text = "Looking Forward"

                        report.update_count(head_pose_text, image)

                # Process pose landmarks for hand and posture detection
                if pose_results.pose_landmarks:
                    landmarks = pose_results.pose_landmarks.landmark

                    left_hand_y = landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST].y * img_h
                    right_hand_y = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST].y * img_h
                    left_shoulder_y = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER].y * img_h
                    right_shoulder_y = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER].y * img_h

                    # Detect if hands are folded
                    if abs(left_hand_y - left_shoulder_y) < 50 and abs(right_hand_y - right_shoulder_y) < 50:
                        hand_pose_text = "Hands Folded"
                    elif left_hand_y > img_h or right_hand_y > img_h:
                        hand_pose_text = "Hands Not Visible"
                    else:
                        hand_pose_text = "Hands Visible"
                    report.update_count(hand_pose_text, image)

                    # Detect if the person is standing straight
                    if abs(left_shoulder_y - right_shoulder_y) < 30:
                        posture_text = "Standing Straight"
                    else:
                        posture_text = "Not Standing Straight"
                    report.update_count(posture_text, image)

            frame_count += 1

        cap.release()
        report.calculate_score()
        return report