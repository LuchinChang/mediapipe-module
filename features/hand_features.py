"""
Hand feature extraction from MediaPipe landmarks
"""
import logging
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass, field
import math

from common.types import HandFeatureData

logger = logging.getLogger(__name__)



class HandFeatures:
    """Extract meaningful features from hand landmarks"""
    
    # MediaPipe hand landmark indices
    WRIST = 0
    THUMB_TIP = 4
    THUMB_IP = 3
    INDEX_TIP = 8
    INDEX_PIP = 6
    MIDDLE_TIP = 12
    MIDDLE_PIP = 10
    MIDDLE_MCP = 9
    RING_TIP = 16
    RING_PIP = 14
    PINKY_TIP = 20
    PINKY_PIP = 18
    
    def extract(self, filtered_landmarks: Optional[Dict]) -> Dict:
        """
        Extract features from filtered landmarks
        
        Returns:
            Dictionary with all hand features (for backward compatibility)
        """
        features = self.extract_typed(filtered_landmarks)
        return features.to_dict()
    
    def extract_typed(self, filtered_landmarks: Optional[Dict]) -> HandFeatureData:
        features = HandFeatureData()
        
        if filtered_landmarks is None:
            return features
        
        left_hand = filtered_landmarks.get('left_hand')
        right_hand = filtered_landmarks.get('right_hand')
        
        # Extract left hand
        if left_hand and len(left_hand) >= 21:
            features.left.visible = True
            wrist = left_hand[self.WRIST]
            features.left.wrist_x = wrist[0]
            features.left.wrist_y = wrist[1]
            features.left.wrist_z = wrist[2]
            features.left.pinch_distance = self._calculate_pinch(left_hand)
            features.left.fingers_extended = self._count_extended_fingers(left_hand, False)
        
        # Extract right hand
        if right_hand and len(right_hand) >= 21:
            features.right.visible = True
            wrist = right_hand[self.WRIST]
            features.right.wrist_x = wrist[0]
            features.right.wrist_y = wrist[1]
            features.right.wrist_z = wrist[2]
            features.right.pinch_distance = self._calculate_pinch(right_hand)
            features.right.fingers_extended = self._count_extended_fingers(right_hand, True)
        
        # Distance between hands
        if features.left.visible and features.right.visible:
            features.hands_distance = self._calculate_hand_distance(left_hand, right_hand)
        
        return features

    def _default_features(self) -> Dict:
        """Return default feature values"""
        return {
            'left_wrist_x': 0.0,  # Added 'left_' prefix
            'left_wrist_y': 0.0,  # Added 'left_' prefix
            'left_wrist_z': 0.0,  # Added 'left_' prefix
            'left_pinch_distance': 0.0,
            'left_fingers_extended': 0,  # Added 'left_' prefix
            'left_hand_visible': False,  # Added 'left_' prefix
            'right_wrist_x': 0.0,
            'right_wrist_y': 0.0,
            'right_wrist_z': 0.0,
            'right_pinch_distance': 0.0,
            'right_fingers_extended': 0,  # ADDED - was missing!
            'right_hand_visible': False,
            'hands_distance': 0.0
        }
    
    def _calculate_pinch(self, landmarks: Optional[List[Tuple[float, float, float]]]) -> float:
        """Calculate thumb-index pinch distance normalized by hand size"""
        if not landmarks or len(landmarks) <= max(self.THUMB_TIP, self.INDEX_TIP, self.WRIST, self.MIDDLE_MCP):
            return 0.0
        
        try:
            thumb_tip = landmarks[self.THUMB_TIP]
            index_tip = landmarks[self.INDEX_TIP]
            wrist = landmarks[self.WRIST]
            middle_mcp = landmarks[self.MIDDLE_MCP]
            
            pinch_dist = math.sqrt(
                (thumb_tip[0] - index_tip[0]) ** 2 +
                (thumb_tip[1] - index_tip[1]) ** 2 +
                (thumb_tip[2] - index_tip[2]) ** 2
            )
            
            palm_width = math.sqrt(
                (wrist[0] - middle_mcp[0]) ** 2 +
                (wrist[1] - middle_mcp[1]) ** 2 +
                (wrist[2] - middle_mcp[2]) ** 2
            )
            
            if palm_width < 1e-6:
                return 0.0
            
            return min(pinch_dist / (palm_width * 2.0), 1.0)
        
        except (IndexError, TypeError):
            return 0.0

    def _calculate_hand_distance(self, left_hand: Optional[List], right_hand: Optional[List]) -> float:
        """Calculate 3D distance between both hand wrists"""
        if not left_hand or not right_hand or len(left_hand) <= self.WRIST or len(right_hand) <= self.WRIST:
            return 0.0
        
        try:
            left_wrist = left_hand[self.WRIST]
            right_wrist = right_hand[self.WRIST]
            
            distance = math.sqrt(
                (left_wrist[0] - right_wrist[0]) ** 2 +
                (left_wrist[1] - right_wrist[1]) ** 2 +
                (left_wrist[2] - right_wrist[2]) ** 2
            )
            
            return min(distance, 1.0)
        
        except (IndexError, TypeError):
            return 0.0
        
    def _count_extended_fingers(self, landmarks: List[Tuple[float, float, float]], is_right_hand: bool = False) -> int:
        """Count extended fingers (0-5)"""
        if len(landmarks) < 21:
            return 0
        
        extended_count = 0
        
        # Thumb: check X coordinate (direction depends on handedness)
        if is_right_hand:
            if landmarks[self.THUMB_TIP][0] < landmarks[self.THUMB_IP][0]:  # Right thumb extends left
                extended_count += 1
        else:
            if landmarks[self.THUMB_TIP][0] > landmarks[self.THUMB_IP][0]:  # Left thumb extends right
                extended_count += 1
        
        # Other fingers: check Y coordinate (same for both hands)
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