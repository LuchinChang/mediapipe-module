"""
Head/face feature extraction from MediaPipe face mesh landmarks
"""
import logging
from typing import Optional, Dict, List
import numpy as np
from common.types import AllFeatureData, HeadFeatureData

logger = logging.getLogger(__name__)

class HeadFeatures:
    """Extract head position and facial features from face mesh"""
    
    # Key face landmarks
    NOSE_TIP = 1
    FOREHEAD = 10
    CHIN = 152
    
    # Eye landmarks
    LEFT_EYE_POINTS = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE_POINTS = [263, 387, 385, 362, 380, 373]
    
    # Eyebrow landmarks
    LEFT_EYEBROW = [70, 63, 105, 66, 107]
    RIGHT_EYEBROW = [300, 293, 334, 296, 336]
    
    # Mouth landmarks
    MOUTH_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308]
    MOUTH_TOP = 13
    MOUTH_BOTTOM = 14
    MOUTH_LEFT = 61
    MOUTH_RIGHT = 291
    
    def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
        """Extract features (returns dict for backward compatibility)"""
        features = self.extract_typed(filtered_landmarks)
        return features.to_dict()
    
    def extract_typed(self, filtered_landmarks: Optional[Dict]) -> HeadFeatureData:
        """Extract features with type safety"""
        features = HeadFeatureData()
        
        if filtered_landmarks is None:
            return features
        
        face = filtered_landmarks.get('face')
        
        if face is None or len(face) < 468:
            return features
        
        features.head_visible = True
        features.face_visible = True
        
        # Head position from nose tip
        nose = face[self.NOSE_TIP]
        features.head_x = nose[0]
        features.head_y = nose[1]
        
        # Eye aspect ratios
        features.left_eye_aspect_ratio = self._calculate_eye_aspect_ratio(
            self.LEFT_EYE_POINTS, face
        )
        features.right_eye_aspect_ratio = self._calculate_eye_aspect_ratio(
            self.RIGHT_EYE_POINTS, face
        )
        
        # Mouth aspect ratio
        features.mouth_aspect_ratio = self._calculate_mouth_aspect_ratio(face)
        
        # Eyebrow height
        features.eyebrow_height = self._calculate_eyebrow_height(face)
        
        return features

    def _calculate_eye_aspect_ratio(self, eye_points: List, landmarks: List) -> float:
        """
        Calculate eye aspect ratio (EAR)
        EAR = (vertical1 + vertical2) / (2 * horizontal)
        """
        try:
            # Get 6 points: [outer_corner, top1, top2, inner_corner, bottom2, bottom1]
            p = [np.array(landmarks[idx][:2]) for idx in eye_points]
            
            # Calculate distances
            vertical1 = np.linalg.norm(p[1] - p[5])  # top1 to bottom1
            vertical2 = np.linalg.norm(p[2] - p[4])  # top2 to bottom2
            horizontal = np.linalg.norm(p[0] - p[3])  # outer to inner corner
            
            if horizontal < 1e-6:
                return 0.0
            
            ear = (vertical1 + vertical2) / (2.0 * horizontal)
            return ear
        except:
            return 0.0
    
    def _calculate_mouth_aspect_ratio(self, landmarks: List) -> float:
        """
        Calculate mouth aspect ratio (MAR)
        MAR = vertical / horizontal
        """
        try:
            top = np.array(landmarks[self.MOUTH_TOP][:2])
            bottom = np.array(landmarks[self.MOUTH_BOTTOM][:2])
            left = np.array(landmarks[self.MOUTH_LEFT][:2])
            right = np.array(landmarks[self.MOUTH_RIGHT][:2])
            
            vertical = np.linalg.norm(top - bottom)
            horizontal = np.linalg.norm(left - right)
            
            if horizontal < 1e-6:
                return 0.0
            
            mar = vertical / horizontal
            return mar
        except:
            return 0.0
    
    def _calculate_eyebrow_height(self, landmarks: List) -> float:
        """
        Calculate eyebrow height normalized by face size
        Returns ratio independent of camera distance
        """
        try:
            # Eyebrow Y positions
            left_brow_y = np.mean([landmarks[idx][1] for idx in self.LEFT_EYEBROW])
            right_brow_y = np.mean([landmarks[idx][1] for idx in self.RIGHT_EYEBROW])
            
            # Eye Y positions
            left_eye_y = np.mean([landmarks[idx][1] for idx in self.LEFT_EYE_POINTS])
            right_eye_y = np.mean([landmarks[idx][1] for idx in self.RIGHT_EYE_POINTS])
            
            # Normalizer: use chin-to-forehead distance
            chin_y = landmarks[self.CHIN][1]
            forehead_y = landmarks[self.FOREHEAD][1]
            face_height = abs(chin_y - forehead_y)
            
            if face_height < 1e-6:
                return 0.0
            
            # Eyebrow-eye distance (negative because Y increases downward)
            left_height = (left_eye_y - left_brow_y) / face_height
            right_height = (right_eye_y - right_brow_y) / face_height
            
            return (left_height + right_height) / 2.0
        except:
            return 0.0