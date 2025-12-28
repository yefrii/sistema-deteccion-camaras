"""
DETECTOR OPTIMIZADO CON MODO DUAL
"""

import cv2
import numpy as np
import mediapipe as mp
from config import (
    FALL_THRESHOLD,
    GRID_MODEL_COMPLEXITY,
    EXPANDED_MODEL_COMPLEXITY,
    MIN_DETECTION_CONFIDENCE,
    MIN_TRACKING_CONFIDENCE,
    GRID_RESOLUTION,
    EXPANDED_RESOLUTION
)

class FallDetector:
    """
    Detector con modo dual: Grid (ligero) y Expandido (preciso)
    """
    
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Detector para GRID (ligero)
        self.pose_grid = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=GRID_MODEL_COMPLEXITY,
            smooth_landmarks=True,
            enable_segmentation=False,
            min_detection_confidence=MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=MIN_TRACKING_CONFIDENCE
        )
        
        # Detector para EXPANDIDA (preciso)
        self.pose_expanded = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=EXPANDED_MODEL_COMPLEXITY,
            smooth_landmarks=True,
            enable_segmentation=False,
            min_detection_confidence=MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=MIN_TRACKING_CONFIDENCE
        )
        
        print(f"✅ Detector dual: Grid={GRID_MODEL_COMPLEXITY}, Expanded={EXPANDED_MODEL_COMPLEXITY}")
    
    def process_frame(self, frame, mode='grid'):
        """
        Procesa frame según el modo
        
        Args:
            frame: Frame de OpenCV
            mode: 'grid' o 'expanded'
        """
        if frame is None:
            return None
        
        # Elegir resolución y detector según modo
        if mode == 'expanded':
            target_res = EXPANDED_RESOLUTION
            pose = self.pose_expanded
        else:
            target_res = GRID_RESOLUTION
            pose = self.pose_grid
        
        # Redimensionar
        h, w = frame.shape[:2]
        if w > target_res[0] or h > target_res[1]:
            frame = cv2.resize(frame, target_res)
        
        # Procesar
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image_rgb.flags.writeable = False
        results = pose.process(image_rgb)
        image_rgb.flags.writeable = True
        
        return results
    
    def detect_fall(self, landmarks, width, height):
        """Detecta caída"""
        try:
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE.value]
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value]
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP.value]
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
            
            hip_y = (left_hip.y + right_hip.y) / 2
            shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
            body_height = abs(hip_y - nose.y)
            
            if body_height < FALL_THRESHOLD:
                return True, nose.y, hip_y, body_height
            
            hip_shoulder_diff = abs(hip_y - shoulder_y)
            if hip_shoulder_diff < 0.1:
                return True, nose.y, hip_y, body_height
            
            return False, nose.y, hip_y, body_height
        except:
            return False, 0, 0, 0
    
    def draw_landmarks(self, frame, results, draw_skeleton=True):
        """Dibuja landmarks"""
        if results and results.pose_landmarks:
            if draw_skeleton:
                self.mp_drawing.draw_landmarks(
                    frame,
                    results.pose_landmarks,
                    self.mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp.solutions.drawing_styles.get_default_pose_landmarks_style()
                )
            else:
                # Solo cuadro verde alrededor de la persona
                landmarks = results.pose_landmarks.landmark
                xs = [lm.x for lm in landmarks if lm.visibility > 0.5]
                ys = [lm.y for lm in landmarks if lm.visibility > 0.5]
                
                if xs and ys:
                    h, w = frame.shape[:2]
                    x1, x2 = int(min(xs) * w), int(max(xs) * w)
                    y1, y2 = int(min(ys) * h), int(max(ys) * h)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        
        return frame
    
    def close(self):
        """Cierra detectores"""
        if self.pose_grid:
            self.pose_grid.close()
        if self.pose_expanded:
            self.pose_expanded.close()
        print("✅ Detectores cerrados")


def annotate_frame(frame, status, info_text="", color=(0, 255, 0)):
    """Añade anotaciones"""
    h, w = frame.shape[:2]
    
    cv2.putText(
        frame, 
        status, 
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        color,
        3,
        cv2.LINE_AA
    )
    
    if info_text:
        cv2.putText(
            frame,
            info_text,
            (20, h - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1,
            cv2.LINE_AA
        )
    
    return frame