"""
Hand feature extraction from MediaPipe landmarks
"""
import logging
from typing import Optional, Dict, List, Tuple
import math

logger = logging.getLogger(__name__)

class HandFeatures:
    """Extract meaningful features from hand landmarks"""
    
    # MediaPipe hand landmark indices
    WRIST = 0
    THUMB_TIP = 4
    INDEX_TIP = 8
    MIDDLE_TIP = 12
    RING_TIP = 16
    PINKY_TIP = 20
    INDEX_PIP = 6
    MIDDLE_PIP = 10
    RING_PIP = 14
    PINKY_PIP = 18
    THUMB_IP = 3
    
    def __init__(self):
        """Initialize hand features extractor"""
        pass
    
    def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
        """
        Extract features from filtered landmarks
        
        Args:
            filtered_landmarks: {'left_hand': [...], 'right_hand': [...]}
        
        Returns:
            Dictionary with all hand features needed for gestures
        """
        features = self._default_features()
        
        if filtered_landmarks is None:
            return features
        
        left_hand = filtered_landmarks.get('left_hand')
        right_hand = filtered_landmarks.get('right_hand')
        
        # Extract left hand features
        if left_hand and len(left_hand) >= 21:
            features['hand_visible'] = True
            wrist = left_hand[self.WRIST]
            features['wrist_x'] = wrist[0]
            features['wrist_y'] = wrist[1]
            features['wrist_z'] = wrist[2]
            features['left_pinch_distance'] = self._calculate_pinch(left_hand)
            features['fingers_extended'] = self._count_extended_fingers(left_hand)
        
        # Extract right hand features
        if right_hand and len(right_hand) >= 21:
            features['right_hand_visible'] = True
            wrist = right_hand[self.WRIST]
            features['right_wrist_x'] = wrist[0]
            features['right_wrist_y'] = wrist[1]
            features['right_wrist_z'] = wrist[2]
            features['right_pinch_distance'] = self._calculate_pinch(right_hand)
        
        # Calculate distance between hands if both visible
        if features['hand_visible'] and features['right_hand_visible']:
            features['hands_distance'] = self._calculate_hand_distance(left_hand, right_hand)
        
        return features
    
    def _default_features(self) -> Dict:
        """Return default feature values"""
        return {
            'wrist_x': 0.0,
            'wrist_y': 0.0,
            'wrist_z': 0.0,
            'left_pinch_distance': 0.0,
            'fingers_extended': 0,
            'hand_visible': False,
            'right_wrist_x': 0.0,
            'right_wrist_y': 0.0,
            'right_wrist_z': 0.0,
            'right_pinch_distance': 0.0,
            'right_hand_visible': False,
            'hands_distance': 0.0
        }
    
    def _calculate_pinch(self, landmarks: List[Tuple[float, float, float]]) -> float:
        """
        Calculate thumb-index pinch distance
        
        Returns:
            Normalized distance 0-1 (0 = fully pinched, 1 = open)
        """
        thumb_tip = landmarks[self.THUMB_TIP]
        index_tip = landmarks[self.INDEX_TIP]
        
        # 3D Euclidean distance
        distance = math.sqrt(
            (thumb_tip[0] - index_tip[0]) ** 2 +
            (thumb_tip[1] - index_tip[1]) ** 2 +
            (thumb_tip[2] - index_tip[2]) ** 2
        )
        
        # Normalize: typical range is 0.0-0.3, map to 0-1
        normalized = min(distance / 0.3, 1.0)
        return normalized
    
    def _calculate_hand_distance(self, left_hand: List, right_hand: List) -> float:
        """
        Calculate 3D distance between both hand wrists
        
        Returns:
            Normalized distance 0-1
        """
        left_wrist = left_hand[self.WRIST]
        right_wrist = right_hand[self.WRIST]
        
        distance = math.sqrt(
            (left_wrist[0] - right_wrist[0]) ** 2 +
            (left_wrist[1] - right_wrist[1]) ** 2 +
            (left_wrist[2] - right_wrist[2]) ** 2
        )
        
        # Normalize: typical range is 0.0-1.0 already in MediaPipe space
        return min(distance, 1.0)
    
    def _count_extended_fingers(self, landmarks: List[Tuple[float, float, float]]) -> int:
        """Count extended fingers (0-5)"""
        if len(landmarks) < 21:
            return 0
        
        extended_count = 0
        
        # Thumb: check X coordinate
        if landmarks[self.THUMB_TIP][0] > landmarks[self.THUMB_IP][0]:
            extended_count += 1
        
        # Other fingers: check Y coordinate
        finger_pairs = [
            (self.INDEX_TIP, self.INDEX_PIP),
            (self.MIDDLE_TIP, self.MIDDLE_PIP),
            (self.RING_TIP, self.RING_PIP),
            (self.PINKY_TIP, self.PINKY_PIP)
        ]
        
        for tip_idx, pip_idx in finger_pairs:
            if landmarks[tip_idx][1] < landmarks[pip_idx][1]:
                extended_count += 1
        
        return extended_count