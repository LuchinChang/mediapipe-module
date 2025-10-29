"""
Movement gesture processors - refactored for typed features
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture
from common.types import AllFeatureData, Hand


class HandXMovement(BaseGesture):
    """Tracks continuous hand X position (horizontal movement)"""
    
    def __init__(self, hand: Hand):
        super().__init__(f"{hand.value}_hand_x", "movement")
        self.hand = hand
        self.current_value = 0.0
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        hands = features.hands
        hand_features = hands.left if self.hand == Hand.LEFT else hands.right
        
        if not hand_features.visible:
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        wrist_x = max(0.0, min(1.0, hand_features.wrist_x))
        self.current_value = wrist_x
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


class HandYMovement(BaseGesture):
    """Tracks continuous hand Y position (vertical movement)"""
    
    def __init__(self, hand: Hand):
        super().__init__(f"{hand.value}_hand_y", "movement")
        self.hand = hand
        self.current_value = 0.0
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        hands = features.hands
        hand_features = hands.left if self.hand == Hand.LEFT else hands.right
        
        if not hand_features.visible:
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        wrist_y = max(0.0, min(1.0, hand_features.wrist_y))
        self.current_value = wrist_y
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


class HandZMovement(BaseGesture):
    """Tracks hand depth (forward/backward from camera)"""
    
    def __init__(self, hand: Hand):
        super().__init__(f"{hand.value}_hand_z", "movement")
        self.hand = hand
        self.current_value = 0.0
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        hands = features.hands
        hand_features = hands.left if self.hand == Hand.LEFT else hands.right
        
        if not hand_features.visible:
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        wrist_z = max(0.0, min(1.0, hand_features.wrist_z))
        self.current_value = wrist_z
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


class HandPinchMovement(BaseGesture):
    """Tracks hand thumb-index distance (pinch amount)"""
    
    def __init__(self, hand: Hand):
        super().__init__(f"{hand.value}_hand_pinch", "movement")
        self.hand = hand
        self.current_value = 0.0
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        hands = features.hands
        hand_features = hands.left if self.hand == Hand.LEFT else hands.right
        
        if not hand_features.visible:
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        pinch_distance = max(0.0, min(1.0, hand_features.pinch_distance))
        self.current_value = pinch_distance
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


class HandDistanceMovement(BaseGesture):
    """Tracks distance between both hands"""
    
    def __init__(self):
        super().__init__("hand_distance", "movement")
        self.current_value = 0.0
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        hands = features.hands
        both_visible = hands.left.visible and hands.right.visible
        
        if not both_visible:
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        distance = max(0.0, min(1.0, hands.hands_distance))
        self.current_value = distance
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


class HeadXMovement(BaseGesture):
    """Tracks head lateral position"""
    
    def __init__(self):
        super().__init__("head_x", "movement")
        self.current_value = 0.5
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        head = features.head
        
        if not head.head_visible:
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        head_x = max(0.0, min(1.0, head.head_x))
        self.current_value = head_x
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }


class HeadYMovement(BaseGesture):
    """Tracks head vertical position"""
    
    def __init__(self):
        super().__init__("head_y", "movement")
        self.current_value = 0.5
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        head = features.head
        
        if not head.head_visible:
            return {
                'type': 'movement',
                'name': self.name,
                'value': self.current_value,
                'timestamp': timestamp
            }
        
        head_y = max(0.0, min(1.0, head.head_y))
        self.current_value = head_y
        
        return {
            'type': 'movement',
            'name': self.name,
            'value': self.current_value,
            'timestamp': timestamp
        }