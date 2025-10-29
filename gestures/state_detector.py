"""
State detector - Hand Finger Count
"""
from typing import Dict, Optional
from .base_gesture import BaseGesture
from common.types import AllFeatureData, Hand


class HandFingerCountState(BaseGesture):
    """Detects discrete finger count state (0-5 fingers extended)"""
    
    def __init__(self, hand: Hand, hysteresis_ms: int = 200):
        super().__init__(f"{hand.value}_hand_finger_count", "state")
        self.hand = hand
        self.current_state = 0
        self.pending_state = None
        self.state_start_time = None
        self.hysteresis_ms = hysteresis_ms
    
    def process(self, features: AllFeatureData, timestamp: float) -> Optional[Dict]:
        if not self.enabled:
            return None
        
        hands = features.hands
        hand_features = hands.left if self.hand == Hand.LEFT else hands.right
        
        if not hand_features.visible:
            return {
                'type': 'state',
                'name': self.name,
                'value': self.current_state,
                'previous_value': self.current_state,
                'changed': False,
                'timestamp': timestamp
            }
        
        finger_count = hand_features.fingers_extended
        
        if finger_count != self.current_state:
            if self.pending_state != finger_count:
                self.pending_state = finger_count
                self.state_start_time = timestamp
            else:
                elapsed_ms = (timestamp - self.state_start_time) * 1000
                
                if elapsed_ms >= self.hysteresis_ms:
                    previous_state = self.current_state
                    self.current_state = finger_count
                    self.pending_state = None
                    self.state_start_time = None
                    
                    return {
                        'type': 'state',
                        'name': self.name,
                        'value': self.current_state,
                        'previous_value': previous_state,
                        'changed': True,
                        'timestamp': timestamp
                    }
        else:
            self.pending_state = None
            self.state_start_time = None
        
        return {
            'type': 'state',
            'name': self.name,
            'value': self.current_state,
            'previous_value': self.current_state,
            'changed': False,
            'timestamp': timestamp
        }