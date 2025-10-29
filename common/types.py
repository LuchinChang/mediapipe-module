"""
Shared types and enums for gesture tracking
"""

from enum import Enum
from typing import Dict
from dataclasses import dataclass

class Hand(Enum):
    """Hand laterality"""
    LEFT = "left"
    RIGHT = "right"
    
@dataclass
class SingleHandFeatureData:
    """Features for one hand"""
    visible: bool = False
    wrist_x: float = 0.0
    wrist_y: float = 0.0
    wrist_z: float = 0.0
    pinch_distance: float = 0.0
    fingers_extended: int = 0

@dataclass
class HandFeatureData:
    """Type-safe container for all hand features"""
    left: SingleHandFeatureData = None
    right: SingleHandFeatureData = None
    hands_distance: float = 0.0
    
    def __post_init__(self):
        if self.left is None:
            self.left = SingleHandFeatureData()
        if self.right is None:
            self.right = SingleHandFeatureData()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for backward compatibility"""
        return {
            'left_hand_visible': self.left.visible,
            'left_wrist_x': self.left.wrist_x,
            'left_wrist_y': self.left.wrist_y,
            'left_wrist_z': self.left.wrist_z,
            'left_pinch_distance': self.left.pinch_distance,
            'left_fingers_extended': self.left.fingers_extended,
            'right_hand_visible': self.right.visible,
            'right_wrist_x': self.right.wrist_x,
            'right_wrist_y': self.right.wrist_y,
            'right_wrist_z': self.right.wrist_z,
            'right_pinch_distance': self.right.pinch_distance,
            'right_fingers_extended': self.right.fingers_extended,
            'hands_distance': self.hands_distance
        }
        
@dataclass
class HeadFeatureData:
    """Type-safe container for head/face features"""
    head_x: float = 0.5
    head_y: float = 0.5
    head_visible: bool = False
    face_visible: bool = False
    left_eye_aspect_ratio: float = 0.0
    right_eye_aspect_ratio: float = 0.0
    mouth_aspect_ratio: float = 0.0
    eyebrow_height: float = 0.0
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for backward compatibility"""
        return {
            'head_x': self.head_x,
            'head_y': self.head_y,
            'head_visible': self.head_visible,
            'face_visible': self.face_visible,
            'left_eye_aspect_ratio': self.left_eye_aspect_ratio,
            'right_eye_aspect_ratio': self.right_eye_aspect_ratio,
            'mouth_aspect_ratio': self.mouth_aspect_ratio,
            'eyebrow_height': self.eyebrow_height
        }
        
@dataclass
class AllFeatureData:
    """Combined features from all sources"""
    hands: HandFeatureData = None
    head: HeadFeatureData = None
    
    def __post_init__(self):
        if self.hands is None:
            self.hands = HandFeatureData()
        if self.head is None:
            self.head = HeadFeatureData()
    
    def to_dict(self) -> Dict:
        """Flatten to single dict for backward compatibility"""
        result = {}
        result.update(self.hands.to_dict())
        result.update(self.head.to_dict())
        return result